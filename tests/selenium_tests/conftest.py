
import sys
import threading
import time
from pathlib import Path

import pytest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

import app

BASE_URL = "http://127.0.0.1:8001"
EVIDENCIAS = ROOT / "evidencias"


@pytest.fixture(scope="session", autouse=True)
def servidor(tmp_path_factory):

    db_original = app.DB_PATH

    app.DB_PATH = (
        tmp_path_factory.mktemp("selenium")
        / "productos_test.db"
    )

    app.initialize()

    servidor = app.ThreadingHTTPServer(
        ("127.0.0.1", 8001),
        app.Handler
    )

    hilo = threading.Thread(
        target=servidor.serve_forever,
        daemon=True
    )

    hilo.start()

    yield

    servidor.shutdown()
    servidor.server_close()
    hilo.join()

    app.DB_PATH = db_original


@pytest.fixture
def driver(servidor, request):

    with app.connection() as db:
        db.execute("DELETE FROM productos")

    navegador = webdriver.Chrome()
    navegador.maximize_window()

    EVIDENCIAS.mkdir(exist_ok=True)

    yield navegador

    time.sleep(1)

    try:
        navegador.save_screenshot(
            str(EVIDENCIAS / f"{request.node.name}.png")
        )
    finally:
        navegador.quit()


@pytest.fixture
def autenticado(driver):

    driver.get(BASE_URL)

    wait = WebDriverWait(driver, 10)

    wait.until(
        EC.visibility_of_element_located(
            (By.ID, "username")
        )
    ).send_keys("admin")

    driver.find_element(
        By.ID, "password"
    ).send_keys("Admin123*")

    driver.find_element(
        By.ID, "loginBtn"
    ).click()

    wait.until(
        EC.visibility_of_element_located(
            (By.ID, "productForm")
        )
    )

    return driver


class Inventario:

    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, 10)

    def campo(self, identificador, valor):
        elemento = self.driver.find_element(
            By.ID, identificador
        )
        elemento.clear()
        elemento.send_keys(str(valor))
        return elemento

    def llenar(self, nombre, descripcion, precio, cantidad):
        self.campo("nombre", nombre)
        self.campo("descripcion", descripcion)
        self.campo("precio", precio)
        self.campo("cantidad", cantidad)

    def guardar(self):
        self.driver.find_element(
            By.ID, "saveBtn"
        ).click()

    def mensaje(self, texto):
        self.wait.until(
            EC.text_to_be_present_in_element(
                (By.ID, "message"), texto
            )
        )

    def buscar(self, nombre):
        filas = self.driver.find_elements(
            By.CSS_SELECTOR, "#productRows tr"
        )

        for fila in filas:
            celdas = fila.find_elements(By.TAG_NAME, "td")

            if len(celdas) >= 6:
                if celdas[1].text == nombre:
                    return fila

        return None

    def esperar_producto(self, nombre):
        return self.wait.until(
            lambda driver: self.buscar(nombre)
        )

    def esperar_ausencia(self, nombre):
        self.wait.until(
            lambda driver: self.buscar(nombre) is None
        )

    def crear(self, nombre, descripcion="Producto de prueba",
              precio=100, cantidad=10):

        self.llenar(nombre, descripcion, precio, cantidad)
        self.guardar()
        self.mensaje("Producto registrado")
        return self.esperar_producto(nombre)

    def editar(self, nombre):
        fila = self.esperar_producto(nombre)

        fila.find_element(
            By.XPATH, ".//button[text()='Editar']"
        ).click()

        self.wait.until(
            EC.text_to_be_present_in_element(
                (By.ID, "formTitle"), "Editar producto"
            )
        )

    def eliminar(self, nombre, confirmar=True):
        fila = self.esperar_producto(nombre)

        fila.find_element(
            By.XPATH, ".//button[text()='Eliminar']"
        ).click()

        alerta = self.wait.until(
            EC.alert_is_present()
        )

        if confirmar:
            alerta.accept()
            self.mensaje("Producto eliminado")
            self.esperar_ausencia(nombre)
        else:
            alerta.dismiss()


@pytest.fixture
def inventario(autenticado):

    return Inventario(autenticado)
