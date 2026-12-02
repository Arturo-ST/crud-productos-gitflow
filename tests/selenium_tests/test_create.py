
from selenium.webdriver.common.by import By


# HU-02 - Camino feliz
def test_HU02_crear_producto(inventario):

    fila = inventario.crear(
        "Teclado Gamer",
        "Teclado mecanico",
        1500,
        10
    )

    celdas = fila.find_elements(By.TAG_NAME, "td")

    assert celdas[1].text == "Teclado Gamer"
    assert celdas[2].text == "Teclado mecanico"
    assert celdas[4].text == "10"


# HU-02 - Prueba negativa
def test_HU02_precio_negativo(inventario):

    inventario.llenar(
        "Producto invalido",
        "Prueba negativa",
        -100,
        5
    )

    inventario.guardar()

    precio = inventario.driver.find_element(
        By.ID, "precio"
    )

    invalido = inventario.driver.execute_script(
        "return arguments[0].validity.rangeUnderflow;",
        precio
    )

    assert invalido is True

    assert inventario.buscar(
        "Producto invalido"
    ) is None


# HU-02 - Prueba de limites
def test_HU02_nombre_longitud_maxima(inventario):

    nombre = "A" * 100

    fila = inventario.crear(
        nombre,
        "Nombre de longitud maxima",
        500,
        5
    )

    celdas = fila.find_elements(By.TAG_NAME, "td")

    assert celdas[1].text == nombre
    assert len(celdas[1].text) == 100
