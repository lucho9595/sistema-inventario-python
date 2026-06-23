# Sistema de Inventario en Python

Proyecto final para gestionar productos desde la terminal usando Python y SQLite.

## Funcionalidades

- Crear automaticamente la base de datos `inventario.db`.
- Registrar nuevos productos.
- Visualizar todos los productos registrados.
- Actualizar productos mediante su ID.
- Eliminar productos mediante su ID.
- Buscar productos por ID, nombre o categoria.
- Generar un reporte de productos con cantidad igual o inferior a un limite indicado.

## Estructura de la tabla

La tabla `productos` contiene:

- `id`: clave primaria autoincremental.
- `nombre`: texto obligatorio.
- `descripcion`: texto.
- `cantidad`: entero obligatorio.
- `precio`: real obligatorio.
- `categoria`: texto.

## Como ejecutar

Desde la carpeta del proyecto:

```bash
python main.py
```

Si Python no esta configurado como `python`, tambien puede ejecutarse con el lanzador de Windows:

```bash
py main.py
```

## Colorama

El programa intenta usar `colorama` para mostrar mensajes con colores. Si no esta instalado, el sistema funciona igual sin colores.

Para instalarlo:

```bash
pip install colorama
```

## Pruebas

```bash
python -m unittest discover -s tests
```
