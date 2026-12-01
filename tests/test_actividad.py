import importlib.util
from datetime import datetime, timezone
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from PIL import Image, ImageChops

spec = importlib.util.spec_from_file_location('actividad', Path(__file__).resolve().parents[1] / 'tools/actividad.py')
actividad = importlib.util.module_from_spec(spec)
spec.loader.exec_module(actividad)

class ActividadTest(unittest.TestCase):
    def test_filtra_autor_forks_y_fecha(self):
        fecha = datetime(2026, 12, 1, 12, tzinfo=timezone.utc)
        repos = [{'name': 'uno', 'fork': False, 'archived': False}, {'name': 'fork', 'fork': True}]
        def datos(url):
            if '/users/' in url:
                return iter(repos)
            return iter([
                {'author': {'login': 'riokuroxi-svg'}, 'commit': {'author': {'date': '2026-12-01T01:00:00Z'}}},
                {'author': {'login': 'alguien'}, 'commit': {'author': {'date': '2026-12-01T01:00:00Z'}}},
                {'author': None, 'commit': {'author': {'date': '2026-12-01T01:00:00Z'}}},
                {'author': {'login': 'riokuroxi-svg'}, 'commit': {'author': {'date': '2026-08-01T01:00:00Z'}}},
            ])
        with patch.object(actividad, 'paginar', side_effect=datos):
            resultado = actividad.consultar(fecha)
        self.assertEqual(resultado['semanas'], [0] * 11 + [1])
        self.assertEqual(resultado['repositorios'], 1)

    def test_paginacion_no_trunca_y_propagacion_de_errores(self):
        with patch.object(actividad, 'pedir', side_effect=[[1] * 100, [2]]):
            self.assertEqual(len(list(actividad.paginar('https://example.test'))), 101)
        with patch.object(actividad, 'pedir', side_effect=RuntimeError('fallo')):
            with self.assertRaises(RuntimeError):
                list(actividad.paginar('https://example.test'))

    def test_ilustraciones_se_mueven(self):
        root = Path(__file__).resolve().parents[1]
        for ruta in ('assets/portada-sakura.gif', 'assets/anime/noche-animada.gif'):
            with self.subTest(ruta=ruta), Image.open(root / ruta) as gif:
                self.assertGreater(gif.n_frames, 15)
                gif.seek(0)
                primero = gif.convert('RGB')
                gif.seek(15)
                siguiente = gif.convert('RGB')
                diferencia = ImageChops.difference(primero, siguiente).convert('L')
                self.assertGreater(sum(n for valor, n in enumerate(diferencia.histogram()) if valor > 16), 500)

    def test_ascii_incluye_escenas_y_movimiento(self):
        ruta = Path(__file__).resolve().parents[1] / 'assets/anime/roxi-ascii-neon.gif'
        with Image.open(ruta) as gif:
            self.assertGreaterEqual(gif.n_frames, 40)
            self.assertEqual(gif.info.get('loop'), 0)
            gif.seek(0)
            primero = gif.convert('RGB')
            gif.seek(3)
            parpadeo = gif.convert('RGB')
            gif.seek(14)
            escena_siguiente = gif.convert('RGB')
            self.assertIsNotNone(ImageChops.difference(primero, parpadeo).getbbox())
            self.assertIsNotNone(ImageChops.difference(primero, escena_siguiente).getbbox())

    def test_adornos_transparentes_y_animados(self):
        root = Path(__file__).resolve().parents[1]
        for ruta in ('assets/divisor-sakura.gif', 'assets/flor-animada.gif'):
            with self.subTest(ruta=ruta), Image.open(root / ruta) as gif:
                self.assertGreater(gif.n_frames, 15)
                gif.seek(0)
                primero = gif.convert('RGBA')
                self.assertEqual(primero.getchannel('A').getextrema(), (0, 255))
                gif.seek(10)
                siguiente = gif.convert('RGBA')
                self.assertIsNotNone(ImageChops.difference(primero, siguiente).getbbox())

    def test_gif_se_anima(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / 'actividad.gif'
            actividad.dibujar({'semanas': list(range(12)), 'repositorios': 3, 'fecha': '2026-12-01'}, dest)
            with Image.open(dest) as gif:
                self.assertGreater(gif.n_frames, 1)
                self.assertEqual(gif.size, (1100, 270))
        with self.assertRaises(ValueError):
            actividad.dibujar({'semanas': [1], 'repositorios': 3, 'fecha': '2026-12-01'})

if __name__ == '__main__':
    unittest.main()
