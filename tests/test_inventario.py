import os
import shutil
import tempfile
import unittest

import main


class InventarioTests(unittest.TestCase):
    def setUp(self):
        self.tmp_dir = tempfile.mkdtemp()
        self.db_path = os.path.join(self.tmp_dir, "inventario_test.db")
        main.crear_tabla(self.db_path)

    def tearDown(self):
        shutil.rmtree(self.tmp_dir)

    def test_crud_busqueda_y_reporte_de_bajo_stock(self):
        producto_id = main.registrar_producto(
            "Teclado",
            "Teclado mecanico compacto",
            5,
            25000.0,
            "Perifericos",
            self.db_path,
        )

        producto = main.buscar_producto_por_id(producto_id, self.db_path)
        self.assertEqual(producto["nombre"], "Teclado")
        self.assertEqual(producto["cantidad"], 5)

        main.actualizar_producto(
            producto_id,
            "Teclado RGB",
            "Teclado mecanico con luces",
            2,
            30000.0,
            "Perifericos",
            self.db_path,
        )

        actualizado = main.buscar_producto_por_id(producto_id, self.db_path)
        self.assertEqual(actualizado["nombre"], "Teclado RGB")
        self.assertEqual(actualizado["cantidad"], 2)

        por_nombre = main.buscar_productos("teclado", "nombre", self.db_path)
        self.assertEqual(len(por_nombre), 1)

        bajo_stock = main.reporte_bajo_stock(2, self.db_path)
        self.assertEqual(len(bajo_stock), 1)

        eliminado = main.eliminar_producto(producto_id, self.db_path)
        self.assertTrue(eliminado)
        self.assertIsNone(main.buscar_producto_por_id(producto_id, self.db_path))


if __name__ == "__main__":
    unittest.main()
