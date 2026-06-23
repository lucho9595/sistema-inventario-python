import sqlite3

DB_NAME = "inventario.db"


try:
    from colorama import Fore, Style, init

    init(autoreset=True)
except ImportError:
    class _Color:
        BLACK = RED = GREEN = YELLOW = BLUE = MAGENTA = CYAN = WHITE = RESET_ALL = ""

    Fore = Style = _Color()


class ConexionInventario(sqlite3.Connection):
    """Conexion SQLite que se cierra al salir del bloque with."""

    def __exit__(self, exc_type, exc_value, traceback):
        resultado = super().__exit__(exc_type, exc_value, traceback)
        self.close()
        return resultado


def conectar(db_path=DB_NAME):
    """Crea una conexion SQLite y permite acceder a las columnas por nombre."""
    conexion = sqlite3.connect(db_path, factory=ConexionInventario)
    conexion.row_factory = sqlite3.Row
    return conexion


def crear_tabla(db_path=DB_NAME):
    """Crea la tabla de productos si todavia no existe."""
    with conectar(db_path) as conexion:
        conexion.execute(
            """
            CREATE TABLE IF NOT EXISTS productos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                descripcion TEXT,
                cantidad INTEGER NOT NULL,
                precio REAL NOT NULL,
                categoria TEXT
            )
            """
        )


def fila_a_diccionario(fila):
    """Convierte una fila SQLite en un diccionario facil de usar."""
    return dict(fila) if fila is not None else None


def registrar_producto(nombre, descripcion, cantidad, precio, categoria, db_path=DB_NAME):
    """Registra un producto nuevo y devuelve su ID."""
    with conectar(db_path) as conexion:
        cursor = conexion.execute(
            """
            INSERT INTO productos (nombre, descripcion, cantidad, precio, categoria)
            VALUES (?, ?, ?, ?, ?)
            """,
            (nombre, descripcion, cantidad, precio, categoria),
        )
        return cursor.lastrowid


def obtener_productos(db_path=DB_NAME):
    """Devuelve todos los productos registrados."""
    with conectar(db_path) as conexion:
        filas = conexion.execute("SELECT * FROM productos ORDER BY id").fetchall()
        return [fila_a_diccionario(fila) for fila in filas]


def buscar_producto_por_id(producto_id, db_path=DB_NAME):
    """Busca un producto por su ID."""
    with conectar(db_path) as conexion:
        fila = conexion.execute(
            "SELECT * FROM productos WHERE id = ?",
            (producto_id,),
        ).fetchone()
        return fila_a_diccionario(fila)


def buscar_productos(valor, campo="nombre", db_path=DB_NAME):
    """Busca productos por nombre o categoria."""
    campos_permitidos = {"nombre", "categoria"}
    if campo not in campos_permitidos:
        raise ValueError("El campo de busqueda debe ser 'nombre' o 'categoria'.")

    with conectar(db_path) as conexion:
        filas = conexion.execute(
            f"SELECT * FROM productos WHERE {campo} LIKE ? ORDER BY id",
            (f"%{valor}%",),
        ).fetchall()
        return [fila_a_diccionario(fila) for fila in filas]


def actualizar_producto(producto_id, nombre, descripcion, cantidad, precio, categoria, db_path=DB_NAME):
    """Actualiza todos los datos de un producto existente."""
    with conectar(db_path) as conexion:
        cursor = conexion.execute(
            """
            UPDATE productos
            SET nombre = ?, descripcion = ?, cantidad = ?, precio = ?, categoria = ?
            WHERE id = ?
            """,
            (nombre, descripcion, cantidad, precio, categoria, producto_id),
        )
        return cursor.rowcount > 0


def eliminar_producto(producto_id, db_path=DB_NAME):
    """Elimina un producto por ID."""
    with conectar(db_path) as conexion:
        cursor = conexion.execute("DELETE FROM productos WHERE id = ?", (producto_id,))
        return cursor.rowcount > 0


def reporte_bajo_stock(limite, db_path=DB_NAME):
    """Devuelve productos con cantidad menor o igual al limite indicado."""
    with conectar(db_path) as conexion:
        filas = conexion.execute(
            "SELECT * FROM productos WHERE cantidad <= ? ORDER BY cantidad, nombre",
            (limite,),
        ).fetchall()
        return [fila_a_diccionario(fila) for fila in filas]


def pedir_texto(mensaje, obligatorio=False):
    while True:
        valor = input(mensaje).strip()
        if valor or not obligatorio:
            return valor
        print(Fore.RED + "Este campo es obligatorio.")


def pedir_entero(mensaje, minimo=None):
    while True:
        try:
            valor = int(input(mensaje))
            if minimo is not None and valor < minimo:
                print(Fore.RED + f"Debe ingresar un numero mayor o igual a {minimo}.")
                continue
            return valor
        except ValueError:
            print(Fore.RED + "Ingrese un numero entero valido.")


def pedir_real(mensaje, minimo=None):
    while True:
        try:
            valor = float(input(mensaje))
            if minimo is not None and valor < minimo:
                print(Fore.RED + f"Debe ingresar un numero mayor o igual a {minimo}.")
                continue
            return valor
        except ValueError:
            print(Fore.RED + "Ingrese un precio valido.")


def pedir_datos_producto():
    """Solicita por terminal todos los datos necesarios de un producto."""
    nombre = pedir_texto("Nombre: ", obligatorio=True)
    descripcion = pedir_texto("Descripcion: ")
    cantidad = pedir_entero("Cantidad: ", minimo=0)
    precio = pedir_real("Precio: ", minimo=0)
    categoria = pedir_texto("Categoria: ")
    return nombre, descripcion, cantidad, precio, categoria


def mostrar_productos(productos):
    if not productos:
        print(Fore.YELLOW + "No se encontraron productos.")
        return

    print(Fore.CYAN + "\nProductos")
    print("-" * 90)
    for producto in productos:
        print(
            f"ID: {producto['id']} | "
            f"Nombre: {producto['nombre']} | "
            f"Cantidad: {producto['cantidad']} | "
            f"Precio: ${producto['precio']:.2f} | "
            f"Categoria: {producto['categoria'] or '-'}"
        )
        print(f"Descripcion: {producto['descripcion'] or '-'}")
        print("-" * 90)


def opcion_registrar():
    datos = pedir_datos_producto()
    producto_id = registrar_producto(*datos)
    print(Fore.GREEN + f"Producto registrado correctamente con ID {producto_id}.")


def opcion_visualizar():
    mostrar_productos(obtener_productos())


def opcion_actualizar():
    producto_id = pedir_entero("ID del producto a actualizar: ", minimo=1)
    if buscar_producto_por_id(producto_id) is None:
        print(Fore.RED + "No existe un producto con ese ID.")
        return

    datos = pedir_datos_producto()
    actualizar_producto(producto_id, *datos)
    print(Fore.GREEN + "Producto actualizado correctamente.")


def opcion_eliminar():
    producto_id = pedir_entero("ID del producto a eliminar: ", minimo=1)
    if eliminar_producto(producto_id):
        print(Fore.GREEN + "Producto eliminado correctamente.")
    else:
        print(Fore.RED + "No existe un producto con ese ID.")


def opcion_buscar():
    print("\n1. Buscar por ID")
    print("2. Buscar por nombre")
    print("3. Buscar por categoria")
    opcion = input("Seleccione una opcion: ").strip()

    if opcion == "1":
        producto_id = pedir_entero("ID del producto: ", minimo=1)
        producto = buscar_producto_por_id(producto_id)
        mostrar_productos([producto] if producto else [])
    elif opcion == "2":
        nombre = pedir_texto("Nombre a buscar: ", obligatorio=True)
        mostrar_productos(buscar_productos(nombre, "nombre"))
    elif opcion == "3":
        categoria = pedir_texto("Categoria a buscar: ", obligatorio=True)
        mostrar_productos(buscar_productos(categoria, "categoria"))
    else:
        print(Fore.RED + "Opcion invalida.")


def opcion_reporte_bajo_stock():
    limite = pedir_entero("Mostrar productos con cantidad igual o inferior a: ", minimo=0)
    mostrar_productos(reporte_bajo_stock(limite))


def mostrar_menu():
    print(Fore.BLUE + "\n=== Sistema de Inventario ===")
    print("1. Registrar nuevo producto")
    print("2. Visualizar productos")
    print("3. Actualizar producto por ID")
    print("4. Eliminar producto por ID")
    print("5. Buscar productos")
    print("6. Reporte de bajo stock")
    print("0. Salir")


def main():
    crear_tabla()
    opciones = {
        "1": opcion_registrar,
        "2": opcion_visualizar,
        "3": opcion_actualizar,
        "4": opcion_eliminar,
        "5": opcion_buscar,
        "6": opcion_reporte_bajo_stock,
    }

    while True:
        mostrar_menu()
        opcion = input("Seleccione una opcion: ").strip()

        if opcion == "0":
            print(Fore.GREEN + "Gracias por usar el sistema de inventario.")
            break

        accion = opciones.get(opcion)
        if accion is None:
            print(Fore.RED + "Opcion invalida. Intente nuevamente.")
        else:
            accion()


if __name__ == "__main__":
    main()
