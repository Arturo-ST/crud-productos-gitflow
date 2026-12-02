# CRUD de Productos — Git Flow

Proyecto académico de Programación III que demuestra un CRUD funcional y el uso de ramas y Pull Requests.

## Tecnologías
- Python 3 (biblioteca estándar)
- SQLite
- HTML, CSS y JavaScript

## Ejecución
```bash
python app.py
```
Abra `http://localhost:8000` en el navegador.

## Funcionalidades
- Registrar, listar, editar y eliminar productos.
- Validar nombre, precio y cantidad.
- Persistencia de productos en SQLite.

## Flujo de ramas
`main` (entrega), `dev` (desarrollo), `qa` (revisión) y cinco ramas `feature/`.

.


---

# Pruebas Automatizadas con Selenium

## Descripción del proyecto

Sistema web de gestión de productos que permite iniciar sesión,
registrar, consultar, actualizar y eliminar productos de un
inventario.

El proyecto incorpora pruebas automatizadas funcionales mediante
Selenium WebDriver, evaluando escenarios positivos, negativos
y de límites.

## Tecnologías utilizadas

- Python
- HTML, CSS y JavaScript
- SQLite
- Selenium WebDriver
- Pytest
- Pytest-HTML
- Google Chrome
- Jira
- Git y GitHub

## Instalación

Clonar el repositorio:

git clone https://github.com/Arturo-ST/crud-productos-gitflow.git

Acceder al proyecto:

cd crud-productos-gitflow

Crear el entorno virtual:

python -m venv .venv

Activar el entorno virtual en Windows:

.venv\Scripts\activate

Instalar las dependencias:

python -m pip install -r requirements.txt

## Ejecución de la aplicación

Ejecutar:

python app.py

Acceder desde el navegador:

http://localhost:8000

Credenciales de demostración:

- Usuario: admin
- Contraseña: Admin123*

## Ejecución de las pruebas automatizadas

Ejecutar el siguiente comando:

python -m pytest tests/selenium_tests -v --html=reporte.html --self-contained-html

Las pruebas utilizan un servidor independiente en el puerto
8001 y una base de datos temporal, evitando modificar los
registros de la aplicación principal.

## Historias de usuario y cobertura

| Historia de usuario | Camino feliz | Negativa | Límites |
|---|---|---|---|
| HU-01: Inicio de sesión | PASSED | PASSED | PASSED |
| HU-02: Registro de productos | PASSED | PASSED | PASSED |
| HU-03: Consulta del inventario | PASSED | PASSED | PASSED |
| HU-04: Actualización de productos | PASSED | PASSED | PASSED |
| HU-05: Eliminación de productos | PASSED | PASSED | PASSED |

## Resultados obtenidos

- Pruebas ejecutadas: 15
- Pruebas aprobadas: 15
- Pruebas fallidas: 0
- Tasa de éxito: 100%

## Evidencias y reporte

Las capturas de pantalla son generadas automáticamente
mediante Selenium WebDriver al finalizar cada escenario.

- Capturas: carpeta evidencias/
- Reporte de ejecución: reporte.html
- Código de pruebas: tests/selenium_tests/

## Gestión de historias de usuario

Las historias de usuario, criterios de aceptación, criterios
de rechazo, escenarios de prueba y resultados se encuentran
documentados en Jira.

Tablero:
https://farmalote.atlassian.net/jira/software/projects/SEL/boards/34

## Consideraciones

La aplicación utiliza credenciales de demostración y está
destinada a fines académicos, no a entornos de producción.
