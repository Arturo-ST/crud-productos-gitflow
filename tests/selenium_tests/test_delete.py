
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC


# HU-05 - Camino feliz
def test_HU05_eliminar_producto(inventario):

    inventario.crear(
        "Audifonos",
        "Audifonos Bluetooth",
        1500,
        10
    )

    inventario.crear(
        "Bocina",
        "Bocina portatil",
        2000,
        5
    )

    inventario.eliminar("Audifonos")

    assert inventario.buscar("Audifonos") is None

    assert inventario.esperar_producto(
        "Bocina"
    ) is not None


# HU-05 - Prueba negativa
def test_HU05_cancelar_eliminacion(inventario):

    inventario.crear(
        "Disco SSD",
        "Almacenamiento de 1 TB",
        4500,
        4
    )

    inventario.eliminar(
        "Disco SSD",
        confirmar=False
    )

    inventario.driver.refresh()

    fila = inventario.esperar_producto("Disco SSD")

    celdas = fila.find_elements(By.TAG_NAME, "td")

    assert celdas[1].text == "Disco SSD"
    assert celdas[4].text == "4"


# HU-05 - Prueba de limites
def test_HU05_eliminar_ultimo_producto(inventario):

    inventario.crear(
        "Memoria USB",
        "Memoria de 64 GB",
        750,
        1
    )

    inventario.eliminar("Memoria USB")

    inventario.wait.until(
        EC.text_to_be_present_in_element(
            (By.ID, "productRows"),
            "No hay productos registrados"
        )
    )

    assert inventario.buscar("Memoria USB") is None

    assert inventario.driver.find_element(
        By.ID, "productForm"
    ).is_displayed()
