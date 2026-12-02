
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC


# HU-03 - Camino feliz
def test_HU03_consultar_producto(inventario):

    inventario.crear(
        "Monitor LED",
        "Monitor de 24 pulgadas",
        8500,
        3
    )

    inventario.driver.refresh()

    fila = inventario.esperar_producto("Monitor LED")

    celdas = fila.find_elements(By.TAG_NAME, "td")

    assert celdas[1].text == "Monitor LED"
    assert celdas[2].text == "Monitor de 24 pulgadas"
    assert celdas[4].text == "3"


# HU-03 - Prueba negativa
def test_HU03_producto_eliminado_no_visible(inventario):

    inventario.crear(
        "Producto temporal",
        "Registro de prueba",
        100,
        1
    )

    inventario.eliminar("Producto temporal")

    inventario.driver.refresh()

    inventario.wait.until(
        EC.text_to_be_present_in_element(
            (By.ID, "productRows"),
            "No hay productos registrados"
        )
    )

    assert inventario.buscar(
        "Producto temporal"
    ) is None


# HU-03 - Prueba de limites
def test_HU03_inventario_vacio(inventario):

    inventario.wait.until(
        EC.text_to_be_present_in_element(
            (By.ID, "productRows"),
            "No hay productos registrados"
        )
    )

    filas = inventario.driver.find_elements(
        By.CSS_SELECTOR, "#productRows tr"
    )

    assert len(filas) == 1

    assert filas[0].text == (
        "No hay productos registrados"
    )

    assert len(
        filas[0].find_elements(By.TAG_NAME, "button")
    ) == 0
