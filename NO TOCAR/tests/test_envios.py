import importlib.util
import io
import json
from pathlib import Path
import stat
import subprocess
import sys
import tempfile
import unittest
import zipfile

from openpyxl import Workbook, load_workbook

PROJECT = Path(__file__).resolve().parents[2]
SCRIPT = PROJECT / 'NO TOCAR/skills/analizador-evidencias/scripts/envios.py'
SPEC = importlib.util.spec_from_file_location('envios', SCRIPT)
engine = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(engine)


class EnvioTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.root = self.base / 'proyecto'
        cfg = self.root / 'NO TOCAR/config'
        cfg.mkdir(parents=True)
        engine.write_json(cfg / 'config.json', engine.read_json(PROJECT / 'NO TOCAR/config/config.json'))
        self.source = self.base / 'evidencia.txt'
        self.source.write_text('Ana García\nPR-001\nTarea A\n19/11/2026', encoding='utf-8')

    def prepare(self):
        return Path(engine.prepare(self.root, 'Cliente', [self.source])['envio'])

    def workbook(self, report):
        with zipfile.ZipFile(report['zip']) as archive:
            [book] = [name for name in archive.namelist() if '/' not in name and name.endswith('.xlsx')]
            return load_workbook(io.BytesIO(archive.read(book)))

    def fill(self, envio, twice=False):
        data = engine.read_json(envio / 'extraccion.json')
        def evidence(value):
            return {'valor': value, 'ubicacion': 'Línea 1', 'cita': value}
        activity = engine.empty_activity('')
        activity['motivos_revision'] = []
        activity['personas'] = [dict(evidence('Ana García'), rol='participante')]
        activity['codigos_proyecto'] = [evidence('PR-001')]
        activity['fecha'] = evidence('2026-11-19')
        activity['tipo_fecha'] = 'realizacion'
        activity['titulo_tarea'] = evidence('=Tarea literal')
        activity['resumen'] = evidence('Actividad revisada')
        data['documentos'][0]['resumen_documento']['descripcion_tarea'] = evidence('Tarea de revisión del modelo')
        data['documentos'][0]['lectura_completa'] = True
        data['documentos'][0]['actividades'] = [activity, activity] if twice else [activity]
        engine.write_json(envio / 'extraccion.json', data)
        catalog = {'personal': [{'nombre': 'Ana García', 'aliases': [], 'origen': 'Personal, A2'}],
                   'proyectos': [{'codigo': 'PR-001', 'aliases': [], 'origen': 'Proyectos, A2'}]}
        engine.write_json(envio / 'catalogo.json', catalog)

    def test_end_to_end_multiple_activities_and_retry(self):
        envio = self.prepare()
        self.fill(envio, twice=True)
        report = engine.finish(self.root, envio)
        self.assertEqual((report['documentos'], report['copias'], report['filas']), (1, 1, 2))
        self.assertEqual(Path(report['zip']).name, 'Cliente - Evidencias.zip')
        wb = self.workbook(report)
        self.addCleanup(wb.close)
        self.assertEqual(wb.sheetnames, ['Resumen', 'DETALLE'])
        ws = wb['DETALLE']
        self.assertEqual([c.value for c in ws[1]], engine.HEADERS)
        self.assertEqual(ws['F2'].value, '=Tarea literal')
        self.assertEqual(ws['F2'].data_type, 's')
        self.assertTrue(ws['E2'].is_date)
        self.assertEqual(ws['B2'].value, 'Ana García')
        self.assertEqual(ws['D2'].value, 'PR-001')
        self.assertEqual(ws['I2'].hyperlink.target, ws['I3'].hyperlink.target)
        with zipfile.ZipFile(report['zip']) as z:
            self.assertEqual(len(z.namelist()), 2)
            self.assertIsNone(z.testzip())
        self.assertEqual(engine.finish(self.root, envio), report)
        Path(report['zip']).unlink()
        repaired = engine.finish(self.root, envio)
        self.assertTrue(Path(repaired['zip']).is_file())

    def test_nombre_zip_con_espacios_acentos_y_reintento_antiguo(self):
        envio = Path(engine.prepare(self.root, 'Empresa Innovación SL', [self.source])['envio'])
        self.fill(envio)
        report = engine.finish(self.root, envio)
        path = Path(report['zip'])
        self.assertEqual(path.name, 'Empresa Innovación SL - Evidencias.zip')
        self.assertTrue(path.is_file())
        self.assertEqual(engine.finish(self.root, envio), report)
        # Una entrega anterior conserva su nombre y puede recuperarse.
        legacy = path.with_name('entrega.zip')
        path.rename(legacy)
        report['zip'] = str(legacy)
        engine.write_json(envio / 'entrega.json', report)
        self.assertEqual(engine.finish(self.root, envio), report)
        self.assertTrue(engine.finish(self.root, envio, review=True)['comprobacion_detalle']['zip_comprobado'])
        legacy.unlink()
        self.assertEqual(engine.finish(self.root, envio), report)
        self.assertTrue(legacy.is_file())
        self.assertFalse(path.exists())

    def test_seven_documents_summary_and_person_task_trace(self):
        sources = []
        for n in range(7):
            source = self.base / f'image{n}.png'
            source.write_bytes(b'identical image bytes')
            sources.append(source)
        envio = Path(engine.prepare(self.root, 'Cliente', sources)['envio'])
        self.fill(envio, twice=True)
        data = engine.read_json(envio / 'extraccion.json')
        activity = data['documentos'][0]['actividades'][0]
        activity['personas'].append({'valor': 'Luis Pérez', 'rol': 'autor',
                                    'ubicacion': 'Firma', 'cita': 'Luis Pérez'})
        for document in data['documentos']:
            document['resumen_documento'] = data['documentos'][0]['resumen_documento']
            document['actividades'] = [activity, activity]
            document['lectura_completa'] = True
        engine.write_json(envio / 'extraccion.json', data)
        report = engine.finish(self.root, envio)
        self.assertEqual(report['filas_resumen'], 7)
        self.assertEqual(report['filas'], 28)
        self.assertEqual(report['entregables'], ['zip'])
        wb = self.workbook(report)
        self.addCleanup(wb.close)
        summary, detail = wb['Resumen'], wb['DETALLE']
        self.assertNotIn('excel', report)
        self.assertEqual(list(Path(report['zip']).parent.iterdir()), [Path(report['zip'])])
        self.assertEqual(summary['H2'].value, 'Ana García')
        self.assertEqual(summary['I2'].value, 'Tarea de revisión del modelo\n=Tarea literal')
        self.assertEqual(summary.max_row, 8)
        self.assertEqual(summary.max_column, 9)
        self.assertIsNone(summary['A2'].value)
        self.assertEqual(summary['B2'].value, 'Ana García\nLuis Pérez')
        self.assertEqual(summary['D2'].value, 'PR-001')
        self.assertEqual(detail['B2'].value, 'Ana García')
        self.assertIsNone(detail['B3'].value)
        self.assertIn('Personal, A2', detail['I2'].comment.text)
        self.assertEqual(summary['F2'].data_type, 's')
        self.assertEqual(summary['F2'].value, '=Tarea literal')

    def test_summary_metadata_missing_catalog_and_multiple_dates(self):
        envio = self.prepare()
        self.fill(envio, twice=True)
        data = engine.read_json(envio / 'extraccion.json')
        doc = data['documentos'][0]
        doc['actividades'][1] = json.loads(json.dumps(doc['actividades'][1]))
        doc['actividades'][1]['fecha']['valor'] = '2026-11-20'
        doc['resumen_documento'] = {
            key: {'valor': value, 'ubicacion': 'Documento', 'cita': value}
            for key, value in [('nombre_principal', 'Ana García'),
                               ('titulo', 'Título global'), ('resumen', 'Resumen global'), ('descripcion_tarea', 'Tarea de composición del plano 21')]}
        engine.write_json(envio / 'extraccion.json', data)
        engine.write_json(envio / 'catalogo.json', {'personal': None, 'proyectos': None})
        report = engine.finish(self.root, envio)
        wb = self.workbook(report)
        self.addCleanup(wb.close)
        self.assertIsNone(wb['Resumen']['E2'].value)
        self.assertIsNone(wb['Resumen']['D2'].value)
        self.assertEqual(wb['Resumen']['F2'].value, 'Título global')
        self.assertIn('Varias fechas', wb['Resumen']['F2'].comment.text)
        self.assertIsNone(wb['DETALLE']['B2'].value)

    def prepare_diagnostic(self):
        roster = self.base / 'Personal_HTML.csv'
        roster.write_text('nombre,aliases\nAna García López,ana.art\n'
                          'Jorge Vidal Pérez,JorgeEquipo\nJorge Peña Costa,JorgeEquipo\n'
                          'Marta Sol Pérez,marta.sol\n', encoding='utf-8')
        self.source.write_text(
            'Actividad 1, 19/11/2026: ana.art, JorgeEquipo y mención a Marta Sol Pérez.\n'
            'Tarea: Modelado del personaje.\n'
            'Actividad 2, enviado 20/11/2026: ana.art, JorgeEquipo y destinataria marta.sol.\n'
            'Tarea: Texturizado del personaje.\n', encoding='utf-8')
        run = [sys.executable, str(SCRIPT)]
        prepared = json.loads(subprocess.check_output(run + ['preparar', '--root', str(self.root),
            '--cliente', 'Cliente', '--personal', str(roster), '--archivos', str(self.source)]))
        envio = Path(prepared['envio'])
        data = engine.read_json(envio / 'extraccion.json')
        def observed(value, location):
            return {'valor': value, 'ubicacion': location, 'cita': value}
        activities = []
        for number, (task, day, kind) in enumerate([
                ('Modelado del personaje', '2026-11-19', 'realizacion'),
                ('Texturizado del personaje', '2026-11-20', 'envio')], 1):
            location = 'Línea ' + str(number * 2 - 1)
            activity = engine.empty_activity('')
            activity.update(motivos_revision=[],
                            titulo_tarea=observed(task, 'Línea ' + str(number * 2)),
                            descripcion_tarea=observed(task, 'Línea ' + str(number * 2)),
                            resumen=observed(task, 'Línea ' + str(number * 2)),
                            fecha=dict(valor=day, ubicacion=location,
                                       cita='19/11/2026' if number == 1 else 'enviado 20/11/2026'),
                            tipo_fecha=kind)
            activity['personas'] = [
                dict(observed('ana.art', location), rol='autor'),
                dict(observed('JorgeEquipo', location), rol='responsable'),
                dict(observed('Marta Sol Pérez' if number == 1 else 'marta.sol', location),
                     rol='mencionado' if number == 1 else 'destinatario')]
            activities.append(activity)
        doc = data['documentos'][0]
        doc.update(lectura_completa=True, incidencias_documento=[], actividades=activities,
                   resumen_documento={'descripcion_tarea': observed('Trabajo sobre el personaje', 'Documento')})
        engine.write_json(envio / 'extraccion.json', data)
        return envio, prepared, roster

    def test_diagnostico_por_deteccion_y_resumen_con_todos_los_nombres_y_tareas(self):
        envio, prepared, roster = self.prepare_diagnostic()
        self.assertEqual(prepared['referencias_importadas'], {'personal': 4})
        imported = prepared['listados_importados']['personal']
        self.assertEqual((imported['registros'], imported['aliases']), (4, 4))
        self.assertEqual(imported['sha256'], engine.digest(roster))
        review = engine.finish(self.root, envio, review=True)
        self.assertEqual(review['personal_en_listado'], 4)
        self.assertEqual(review['filas_con_nombre_detectado'], 6)
        self.assertEqual(review['filas_con_nombre_bonificado'], 4)
        self.assertEqual(review['nombres_sin_cruce'], ['JorgeEquipo'])
        self.assertEqual(review['listado_personal']['aliases'], 4)
        self.assertEqual(review['listado_personal']['archivos'],
                         [{'archivo': roster.name, 'sha256': engine.digest(roster)}])
        diagnostics = review['diagnostico_sin_cruce']
        self.assertEqual(len(diagnostics), 2)
        self.assertEqual([d['actividad'] for d in diagnostics], [1, 2])
        self.assertEqual([d['fila_detalle'] for d in diagnostics], [3, 6])
        self.assertEqual([d['ubicacion'] for d in diagnostics], ['Línea 1', 'Línea 3'])
        self.assertTrue(all(d['archivo'] == self.source.name and d['nombre_literal'] == 'JorgeEquipo'
                            and 'ambigua' in ' '.join(d['motivos']) for d in diagnostics))
        self.assertEqual(review['comprobacion_detalle']['estado'], 'previsto')
        self.assertFalse(review['comprobacion_detalle']['zip_comprobado'])
        self.assertFalse((envio / 'entrega.json').exists())
        report = engine.finish(self.root, envio)
        self.assertEqual((report['documentos'], report['filas_resumen'], report['filas']), (1, 1, 6))
        book = self.workbook(report)
        self.addCleanup(book.close)
        summary, detail = book['Resumen'], book['DETALLE']
        self.assertEqual([cell.value for cell in summary[1]], engine.SUMMARY_HEADERS)
        self.assertEqual([cell.value for cell in detail[1]], engine.HEADERS)
        self.assertEqual(summary.max_row, 2)
        self.assertEqual(summary['B2'].value, 'ana.art\nJorgeEquipo\nMarta Sol Pérez\nmarta.sol')
        self.assertEqual(summary['H2'].value, 'Ana García López\nMarta Sol Pérez')
        self.assertEqual(summary['I2'].value,
                         'Trabajo sobre el personaje\nModelado del personaje\nTexturizado del personaje')
        self.assertIsNone(summary['E2'].value)
        self.assertEqual([detail.cell(row, 1).value for row in range(2, 8)],
                         ['ana.art', 'JorgeEquipo', 'Marta Sol Pérez', 'ana.art', 'JorgeEquipo', 'marta.sol'])
        self.assertEqual([detail.cell(row, 2).value for row in range(2, 8)],
                         ['Ana García López', None, 'Marta Sol Pérez', 'Ana García López', None, 'Marta Sol Pérez'])
        self.assertEqual(detail['E2'].value.strftime('%Y-%m-%d'), '2026-11-19')
        self.assertEqual(detail['E5'].value.strftime('%Y-%m-%d'), '2026-11-20')
        self.assertIn('Fecha de referencia (envio)', detail['J5'].value)
        self.assertIn('tipo_fecha: envio', detail['I5'].comment.text)
        self.assertIn('enviado 20/11/2026', detail['I5'].comment.text)
        with zipfile.ZipFile(report['zip']) as archive:
            self.assertEqual(len(archive.namelist()), 2)
            for row in range(2, 8):
                target = engine.unquote(detail.cell(row, 9).hyperlink.target)
                self.assertIn(target, archive.namelist())
            self.assertNotIn(roster.name, archive.namelist())
        completed_review = engine.finish(self.root, envio, review=True)
        self.assertEqual(completed_review['comprobacion_detalle']['estado'], 'verificado')
        self.assertTrue(completed_review['comprobacion_detalle']['zip_comprobado'])
        self.assertEqual(completed_review['diagnostico_sin_cruce'], diagnostics)
        self.assertEqual(engine.finish(self.root, envio), report)

    def test_comprueba_correspondencia_entre_extraccion_y_detalle(self):
        envio, _, _ = self.prepare_diagnostic()
        extraction = engine.read_json(envio / 'extraccion.json')
        rows, _ = engine.build_rows(engine.read_json(envio / 'manifiesto.json'), extraction,
                                    engine.read_json(envio / 'catalogo.json'))
        engine.verify_detection_rows(extraction, rows)
        for wrong in [rows[:-1], rows + [rows[0]]]:
            with self.assertRaisesRegex(ValueError, 'fila por detección'):
                engine.verify_detection_rows(extraction, wrong)
        altered = json.loads(json.dumps(rows, default=str))
        altered[0]['values'][0] = 'Persona inventada'
        with self.assertRaisesRegex(ValueError, 'fila por detección'):
            engine.verify_detection_rows(extraction, altered)

    def test_revisar_verifica_el_excel_dentro_del_zip(self):
        envio, _, _ = self.prepare_diagnostic()
        report = engine.finish(self.root, envio)
        book = self.workbook(report)
        book['DETALLE'].delete_rows(2)
        stream = io.BytesIO()
        book.save(stream)
        book.close()
        with zipfile.ZipFile(report['zip']) as archive:
            files = {name: archive.read(name) for name in archive.namelist()}
        name = next(name for name in files if name.endswith('.xlsx'))
        files[name] = stream.getvalue()
        with zipfile.ZipFile(report['zip'], 'w') as archive:
            for name, content in files.items():
                archive.writestr(name, content)
        receipt = engine.read_json(envio / 'entrega.json')
        receipt['zip_sha256'] = engine.digest(report['zip'])
        engine.write_json(envio / 'entrega.json', receipt)
        with self.assertRaisesRegex(ValueError, 'recuentos de Excel|valores extraídos'):
            engine.finish(self.root, envio, review=True)

    def test_zip_con_copia_ausente_se_rechaza(self):
        envio, _, _ = self.prepare_diagnostic()
        report = engine.finish(self.root, envio)
        extraction = engine.read_json(envio / 'extraccion.json')
        manifest = engine.read_json(envio / 'manifiesto.json')
        rows, _ = engine.build_rows(manifest, extraction, engine.read_json(envio / 'catalogo.json'))
        summaries = engine.build_summary_rows(manifest, extraction, rows)
        broken = self.base / 'incompleto.zip'
        with zipfile.ZipFile(report['zip']) as source, zipfile.ZipFile(broken, 'w') as target:
            for name in source.namelist():
                if name.endswith('.xlsx'):
                    target.writestr(name, source.read(name))
        with self.assertRaisesRegex(ValueError, 'evidencias de DETALLE'):
            engine.verify_zip(broken, rows, summaries)

    def test_same_client_same_files_produces_separate_shipments(self):
        first, second = self.prepare(), self.prepare()
        self.assertNotEqual(first, second)
        for envio in [first, second]:
            self.fill(envio)
        one = engine.finish(self.root, first)
        original_hash = engine.digest(one['zip'])
        two = engine.finish(self.root, second)
        self.assertNotEqual(one['zip'], two['zip'])
        self.assertEqual(engine.digest(one['zip']), original_hash)
        self.assertEqual(two['documentos'], 1)

    def test_catalog_matching_full_names_codes_and_ambiguous_aliases(self):
        indexes = engine.catalog_indexes({'personal': [
            {'nombre': 'Ana García', 'aliases': ['A. García'], 'origen': 'A2'},
            {'nombre': 'Alba García', 'aliases': ['A. García'], 'origen': 'A3'}], 'proyectos': None})
        reasons = []
        self.assertEqual(engine.matches([' ANA   GARCÍA '], indexes['personal'], 'personal', reasons), 'Ana García')
        self.assertEqual(engine.matches(['Ana'], indexes['personal'], 'personal', reasons), '')
        self.assertEqual(engine.matches(['A. García'], indexes['personal'], 'personal', reasons), '')
        self.assertTrue(any('ambigua' in v for v in reasons))
        self.assertNotEqual(engine.normalized('PR-001'), engine.normalized('PR-1'))
        self.assertNotEqual(engine.normalized('PR-001'), engine.normalized('PR001'))

    def test_accounts_from_reference_workbook_to_both_sheets(self):
        roster = self.base / 'Equipo.xlsx'
        wb = Workbook()
        wb.active.append(['Apellidos, Nombre', 'Usuario', 'Alias'])
        for values in [('Gil, Javier', '', ''), ('Costa, Vicente', '', ''),
                       ('Vidal, Jorge', '', ''), ('Peña, Jorge', '', ''),
                       ('Luz Mora', 'art42', 'art_42')]:
            wb.active.append(values)
        wb.save(roster)
        other = self.base / 'historial.txt'
        other.write_text('JorgeEquipo', encoding='utf-8')
        run = [sys.executable, str(SCRIPT)]
        envio = Path(json.loads(subprocess.check_output(run + ['preparar', '--root', str(self.root),
            '--cliente', 'Prueba', '--personal', str(roster), '--archivos', str(self.source), str(other)]))['envio'])
        data = engine.read_json(envio / 'extraccion.json')
        def person(value, **kwargs):
            return dict(valor=value, ubicacion='Historial', cita=value, rol='mencionado', **kwargs)
        scope = {'ambito_cuenta': 'Git Equipo'}
        suffix = {'valor': 'Equipo', 'ubicacion': 'Espacio de trabajo',
                  'cita': 'Equipo: VicenteEquipo, JorgeEquipo'}
        profile = dict(valor='Jorge Vidal', ubicacion='Ficha del usuario', cita='JorgeEquipo · Jorge Vidal')
        data['documentos'][0]['actividades'][0]['personas'] = [
            person('Xavi'), person('Vicente.Equipo', sufijo_equipo=suffix),
            person('JorgeEquipo', perfil_vinculado=profile, **scope)]
        data['documentos'][1]['actividades'][0]['personas'] = [
            person('JorgeEquipo', **scope), person('JorgeEquipo', ambito_cuenta='Otro Git'),
            person('Jorge-Equipo', sufijo_equipo=suffix), person('Vicente'), person('art42'),
            person('art_42'), person('vicentedesignEquipo', sufijo_equipo=suffix),
            person('Xavi', identidad_dudosa=True)]
        engine.write_json(envio / 'extraccion.json', data)
        args = ['--root', str(self.root), '--envio', str(envio)]
        review = json.loads(subprocess.check_output(run + ['revisar'] + args))
        self.assertEqual(review['personal_en_listado'], 5)
        self.assertEqual(review['filas_con_nombre_detectado'], 11)
        self.assertEqual(review['filas_con_nombre_bonificado'], 7)
        self.assertIn('Jorge-Equipo', review['nombres_sin_cruce'])
        self.assertFalse((envio / 'entrega.json').exists())
        book = self.workbook(json.loads(subprocess.check_output(run + ['completar'] + args)))
        self.addCleanup(book.close)
        detail = book['DETALLE']
        self.assertEqual([detail.cell(i, 2).value for i in range(2, 13)],
                         ['Gil, Javier', 'Costa, Vicente', 'Vidal, Jorge', 'Vidal, Jorge', None,
                          None, 'Costa, Vicente', 'Luz Mora', 'Luz Mora', None, None])
        self.assertIn('JorgeEquipo · Jorge Vidal', detail['I5'].comment.text)
        self.assertIn('Equipo.xlsx', detail['I5'].comment.text)
        self.assertEqual(book['Resumen']['H3'].value, 'Vidal, Jorge\nCosta, Vicente\nLuz Mora')
        self.assertEqual(detail['A3'].value, 'Vicente.Equipo')

    def test_crosses_visible_truncations_without_overwriting_literal(self):
        envio = self.prepare()
        self.fill(envio)
        extraction = engine.read_json(envio / 'extraccion.json')
        person = extraction['documentos'][0]['actividades'][0]['personas'][0]
        person.update(valor='Elena Valde…', cita='Assigned To: Elena Valde…')
        engine.write_json(envio / 'extraccion.json', extraction)
        catalog = {'personal': [{'nombre': 'Valdés Ortiz, Elena', 'aliases': [], 'origen': 'Personal, A2'}]}
        engine.write_json(envio / 'catalogo.json', catalog)

        manifest = engine.read_json(envio / 'manifiesto.json')
        rows, _ = engine.build_rows(manifest, extraction, catalog)
        self.assertEqual(rows[0]['values'][:2], ['Elena Valde…', 'Valdés Ortiz, Elena'])
        self.assertIn('Nombre recortado con prefijo único', rows[0]['citas'])
        self.assertFalse(engine.finish(self.root, envio, review=True)['nombres_sin_cruce'])

        catalog['personal'].append({'nombre': 'Elena Valderrama', 'aliases': [], 'origen': 'Personal, A3'})
        rows, _ = engine.build_rows(manifest, extraction, catalog)
        self.assertEqual(rows[0]['values'][:2], ['Elena Valde…', ''])
        self.assertIn('ambigua', rows[0]['motivos_sin_cruce'][0])
        index = engine.catalog_indexes(catalog)['personal']
        self.assertFalse(engine.personal_candidates('Elena Va...', index))
        self.assertFalse(engine.personal_candidates('Valde…', index))
        self.assertFalse(engine.personal_candidates('Elena Valde-17...', index))
        self.assertEqual(engine.personal_candidates('Elena Valdes...', index), {'Valdés Ortiz, Elena'})

    def test_conflicting_profiles_and_nicknames(self):
        def observed(name):
            return {'valor': name, 'ubicacion': 'Perfil', 'cita': 'cuenta42 · ' + name}
        people = [dict(valor='cuenta42', ambito_cuenta='Estudio', perfil_vinculado=observed(name))
                  for name in ('Javier Mora', 'Xavier Sol')]
        profiles = engine.collect_profiles([{'id': 'doc1', 'actividades': [{'personas': people}]}])
        index = engine.catalog_indexes({'personal': [
            {'nombre': n, 'origen': 'Personal, fila ' + str(i)}
            for i, n in enumerate(('Javier Mora', 'Xavier Sol'), 2)]})['personal']
        for person in [*people, {'valor': 'Xavi'}]:
            reasons = []
            self.assertEqual(engine.resolve_person(person, index, profiles, reasons, []), '')
            self.assertTrue(reasons)

    def test_names_and_decorated_codes_in_delivered_zip(self):
        envio = self.prepare()
        self.fill(envio)
        data = engine.read_json(envio / 'extraccion.json')
        activity = data['documentos'][0]['actividades'][0]
        def run(name, code, people):
            activity['personas'][0].update(valor=name, cita='Responsable: ' + name)
            activity['codigos_proyecto'][0].update(valor=code, cita=code)
            # Cada prueba tiene su propio envío.
            current = self.prepare()
            self.fill(current)
            data['envio_id'] = current.name
            engine.write_json(current / 'extraccion.json', data)
            cat = engine.read_json(current / 'catalogo.json')
            cat['personal'] = [{'nombre': n, 'origen': 'Personal.xlsx, A2', 'aliases': []} for n in people]
            engine.write_json(current / 'catalogo.json', cat)
            wb = self.workbook(engine.finish(self.root, current))
            self.addCleanup(wb.close)
            return [wb['Resumen'][c].value for c in ['H2', 'D2']] + [wb['DETALLE']['B2'].value]
        self.assertEqual(run('A. García', 'plano_PR-001_004', ['Ana García']),
                         ['Ana García', 'PR-001', 'Ana García'])
        self.assertEqual(run('Fran', 'PR-0012', ['Francisco López']), ['Francisco López', None, 'Francisco López'])
        self.assertEqual(run('Ana', 'PR-001', ['Ana García', 'Ana Pérez']), [None, 'PR-001', None])
        self.assertTrue(engine.embedded_code('seq_atlas042_comp', 'atlas'))
        self.assertFalse(engine.embedded_code('atlasmar042', 'atlas'))

    def test_cli_imports_reference_workbook_and_publishes_literal_and_canonical_columns(self):
        path = self.base / 'Listados.xlsx'
        wb = Workbook()
        wb.active.title = 'Personal'
        wb.active.append(['Equipo 2026'])
        wb.active.append(['Nombre', 'Apellidos'])
        wb.active.append(['Ana', 'García López'])
        projects = wb.create_sheet('Proyectos')
        projects.append(['Código de proyecto'])
        projects.append(['PR-001'])
        wb.save(path)
        for people, codes in [(True, True), (False, False), (True, False), (False, True)]:
            with self.subTest(people=people, codes=codes):
                cmd = [sys.executable, str(SCRIPT), 'preparar', '--root', str(self.root),
                       '--cliente', 'Cliente', '--archivos', str(self.source)]
                if people:
                    cmd += ['--personal', str(path)]
                if codes:
                    cmd += ['--proyectos', str(path)]
                envio = Path(json.loads(subprocess.check_output(cmd))['envio'])
                extracted = engine.read_json(envio / 'extraccion.json')
                doc = extracted['documentos'][0]
                activity = doc['actividades'][0]
                def observed(value):
                    return {'valor': value, 'ubicacion': 'Captura, panel de tarea', 'cita': value}
                activity['personas'] = [dict(observed('A. García'), rol='autor')]
                activity['codigos_proyecto'] = [observed('shot_PR-001_042')]
                activity['descripcion_tarea'] = observed('Compositing del plano 042')
                activity['motivos_revision'] = []
                doc['lectura_completa'] = True
                engine.write_json(envio / 'extraccion.json', extracted)
                report = json.loads(subprocess.check_output(
                    [sys.executable, str(SCRIPT), 'completar', '--root', str(self.root), '--envio', str(envio)]))
                book = self.workbook(report)
                self.addCleanup(book.close)
                detail = book['DETALLE']
                self.assertEqual([c.value for c in detail[1][:4]],
                                 ['NOMBRE DETECTADO', 'NOMBRE BONIFICADO', 'CÓDIGO DETECTADO', 'CÓDIGO BONIFICADO'])
                self.assertEqual([c.value for c in detail[2][:4]],
                                 ['A. García', 'Ana García López' if people else None,
                                  'shot_PR-001_042', 'PR-001' if codes else None])
                self.assertEqual(detail['K2'].value, 'Compositing del plano 042')
                self.assertEqual(book['Resumen']['I2'].value, detail['K2'].value)
                self.assertEqual(book['Resumen']['H2'].value, detail['B2'].value)
                self.assertEqual(book['Resumen']['D2'].value, detail['D2'].value)

    def test_no_catalog_and_unreadable_file_retained(self):
        envio = self.prepare()
        report = engine.finish(self.root, envio)
        self.assertEqual(report['filas'], 1)
        self.assertEqual(report['filas_con_revision'], 1)
        wb = self.workbook(report)
        self.addCleanup(wb.close)
        self.assertIn('Listado de personal bonificado no aportado', wb['DETALLE']['J2'].value)
        self.assertIn('Lectura incompleta', wb['DETALLE']['J2'].value)
        self.assertIsNone(wb['DETALLE']['B2'].value)

    def test_tampered_original_or_extraction_is_blocked(self):
        envio = self.prepare()
        self.fill(envio)
        self.source.write_text('modificado', encoding='utf-8')
        with self.assertRaisesRegex(ValueError, 'original ha cambiado'):
            engine.finish(self.root, envio)

    def test_output_tampering_and_changed_completed_data_blocked(self):
        envio = self.prepare()
        self.fill(envio)
        report = engine.finish(self.root, envio)
        original_extraction = (envio / 'extraccion.json').read_bytes()
        data = engine.read_json(envio / 'extraccion.json')
        data['documentos'][0]['incidencias_documento'] = ['Cambio']
        engine.write_json(envio / 'extraccion.json', data)
        with self.assertRaisesRegex(ValueError, 'otros datos'):
            engine.finish(self.root, envio)
        (envio / 'extraccion.json').write_bytes(original_extraction)
        Path(report['zip']).write_bytes(b'alterado')
        with self.assertRaisesRegex(ValueError, 'salida anterior ha cambiado'):
            engine.finish(self.root, envio)

    def test_secure_zip_paths_symlinks_and_duplicate_names(self):
        limits = engine.read_json(PROJECT / 'NO TOCAR/config/config.json')['limites']
        for names in [['../escape.txt'], ['/absoluta'], ['C:/ruta.txt'], ['a\\b.txt'], ['A.txt', 'a.txt']]:
            memory = io.BytesIO()
            with zipfile.ZipFile(memory, 'w') as archive:
                for name in names:
                    archive.writestr(name, 'dato')
            with zipfile.ZipFile(memory) as archive:
                with self.assertRaises(ValueError):
                    engine.safe_members(archive, limits)
        memory = io.BytesIO()
        with zipfile.ZipFile(memory, 'w') as archive:
            info = zipfile.ZipInfo('enlace')
            info.external_attr = (stat.S_IFLNK | 0o777) << 16
            archive.writestr(info, '/etc/passwd')
        with zipfile.ZipFile(memory) as archive:
            with self.assertRaises(ValueError):
                engine.safe_members(archive, limits)

    def test_valid_zip_keeps_identical_documents_and_unknown_format(self):
        archive = self.base / 'documentos.zip'
        with zipfile.ZipFile(archive, 'w') as z:
            z.writestr('carpeta/uno.txt', 'idéntico')
            z.writestr('carpeta/dos.txt', 'idéntico')
            z.writestr('corrupto.unknown', b'\x00\x01')
        envio = Path(engine.prepare(self.root, 'Cliente', [archive])['envio'])
        report = engine.finish(self.root, envio)
        self.assertEqual((report['documentos'], report['copias'], report['filas']), (3, 3, 3))
        wb = self.workbook(report)
        self.addCleanup(wb.close)
        notes = '\n'.join(str(wb['DETALLE'].cell(r, 10).value) for r in range(2, 5))
        self.assertIn('Archivo idéntico', notes)
        self.assertIn('Formato sin lector', notes)


if __name__ == '__main__':
    unittest.main()
