
from selenium.webdriver.common.by import By


# HU-04 - Camino feliz
def test_HU04_actualizar_producto(inventario):

    inventario.crear(
        "Mouse USB",
        "Mouse original",
        500,
        10
    )

    inventario.editar("Mouse USB")

    inventario.llenar(
        "Mouse Inalambrico",
        "Mouse actualizado",
        850,
        20
    )

    inventario.guardar()
    inventario.mensaje("Producto actualizado")

    fila = inventario.esperar_producto(
        "Mouse Inalambrico"
    )

    celdas = fila.find_elements(By.TAG_NAME, "td")

    assert celdas[1].text == "Mouse Inalambrico"
    assert celdas[2].text == "Mouse actualizado"
    assert celdas[4].text == "20"

    assert inventario.buscar("Mouse USB") is None


# HU-04 - Prueba negativa
def test_HU04_cantidad_negativa(inventario):

    inventario.crear(
        "Laptop",
        "Equipo portatil",
        35000,
        5
    )

    inventario.editar("Laptop")

    cantidad = inventario.campo("cantidad", -5)

    inventario.guardar()

    invalido = inventario.driver.execute_script(
        "return arguments[0].validity.rangeUnderflow;",
        cantidad
    )

    assert invalido is True

    inventario.driver.refresh()

    fila = inventario.esperar_producto("Laptop")

    celdas = fila.find_elements(By.TAG_NAME, "td")

    assert celdas[4].text == "5"


# HU-04 - Prueba de limites
def test_HU04_cantidad_cero(inventario):

    inventario.crear(
        "Impresora",
        "Impresora multifuncional",
        12000,
        5
    )

    inventario.editar("Impresora")

    inventario.campo("cantidad", 0)

    inventario.guardar()
    inventario.mensaje("Producto actualizado")

    inventario.wait.until(
        lambda driver:
        inventario.esperar_producto("Impresora")
        .find_elements(By.TAG_NAME, "td")[4].text == "0"
    )

    fila = inventario.esperar_producto("Impresora")

    assert fila.find_elements(
        By.TAG_NAME, "td"
    )[4].text == "0"
