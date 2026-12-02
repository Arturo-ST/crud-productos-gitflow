
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

URL = "http://127.0.0.1:8001"


# HU-01 - Camino feliz
def test_HU01_login_exitoso(driver):

    driver.get(URL)

    driver.find_element(
        By.ID, "username"
    ).send_keys("admin")

    driver.find_element(
        By.ID, "password"
    ).send_keys("Admin123*")

    driver.find_element(
        By.ID, "loginBtn"
    ).click()

    WebDriverWait(driver, 10).until(
        EC.visibility_of_element_located(
            (By.ID, "productForm")
        )
    )

    assert "Gestión de productos" in driver.title


# HU-01 - Prueba negativa
def test_HU01_login_incorrecto(driver):

    driver.get(URL)

    driver.find_element(
        By.ID, "username"
    ).send_keys("admin")

    driver.find_element(
        By.ID, "password"
    ).send_keys("incorrecta")

    driver.find_element(
        By.ID, "loginBtn"
    ).click()

    WebDriverWait(driver, 10).until(
        EC.text_to_be_present_in_element(
            (By.ID, "loginMessage"),
            "Usuario o contraseña incorrectos"
        )
    )

    assert "login.html" in driver.current_url


# HU-01 - Prueba de límites
def test_HU01_login_limite(driver):

    driver.get(URL)

    usuario = driver.find_element(
        By.ID, "username"
    )

    usuario.send_keys("a" * 51)

    assert len(usuario.get_attribute("value")) == 50

    driver.find_element(
        By.ID, "password"
    ).send_keys("Admin123*")

    driver.find_element(
        By.ID, "loginBtn"
    ).click()

    WebDriverWait(driver, 10).until(
        EC.text_to_be_present_in_element(
            (By.ID, "loginMessage"),
            "Usuario o contraseña incorrectos"
        )
    )

    assert "login.html" in driver.current_url
