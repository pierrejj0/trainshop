# 🏋️ Train Shop — Tienda online con probador virtual

Tienda online desarrollada en **Django** para **Train Shop** (@trainshop.ec), un emprendimiento real de implementos deportivos en Machala, Ecuador. Además del flujo de compra completo, incluye un **probador virtual** que recomienda la talla ideal a partir de las medidas del cliente o de una foto de cuerpo entero.

🔗 **Demo en vivo:** [trainshop.pythonanywhere.com](https://trainshop.pythonanywhere.com)

<!-- Agrega capturas en docs/capturas/ y descomenta estas líneas:
![Inicio](docs/capturas/inicio.png)
![Probador virtual](docs/capturas/probador.png)
-->

---

## ✨ Funcionalidades

- **Catálogo** por categorías, con buscador, variantes de color y ficha detallada de cada producto.
- **Carrito de compras** y **checkout** con datos de entrega (envío a domicilio o retiro).
- **Métodos de pago:** tarjeta (simulada, con validación de número mediante el algoritmo de Luhn), transferencia, depósito y efectivo contra entrega.
- **Seguimiento de pedidos:** "Mis pedidos" y consulta de pedidos con sus estados (pendiente, pagado, enviado, entregado).
- **Probador virtual por medidas:** compara la medida del cliente con el rango de cada talla y le indica cómo le quedaría cada una (ajustado, ideal u holgado).
- **Probador con foto (IA en el navegador):** con **MediaPipe Pose** detecta puntos del cuerpo y estima las medidas a partir de la estatura del cliente. La foto **nunca sale del dispositivo**: todo se procesa en el navegador.
- **Panel de administración** en español para gestionar productos, tallas, colores, fotos y pedidos.
- Contacto directo por **WhatsApp** desde cada producto.

## 🛠️ Tecnologías

| Área | Herramientas |
|---|---|
| Backend | Python, Django |
| Frontend | HTML, CSS, JavaScript |
| IA / visión | MediaPipe Pose (Google) |
| Base de datos | SQLite |
| Imágenes | Pillow |
| Despliegue | PythonAnywhere |
| Control de versiones | Git y GitHub |

## 📁 Estructura

```
trainshop/
├── config/          # Configuración del proyecto Django
├── tienda/          # App principal: modelos, vistas, carrito, pagos y probador
│   ├── management/  # Comando cargar_catalogo (carga de productos)
│   ├── templates/   # Plantillas HTML
│   └── static/      # CSS, JavaScript e imágenes
├── catalogo_fotos/  # Fotos del catálogo
└── docs/bitacora/   # Bitácora diaria del desarrollo
```

## 🚀 Instalación local

```bash
# 1. Clonar el repositorio
git clone https://github.com/pierrejj0/trainshop.git
cd trainshop

# 2. Crear y activar el entorno virtual
python -m venv entorno
entorno\Scripts\activate        # Windows
# source entorno/bin/activate   # Linux / Mac

# 3. Instalar dependencias
pip install -r requirements.txt

# 4. Crear la base de datos y cargar el catálogo
python manage.py migrate
python manage.py cargar_catalogo

# 5. Crear un administrador y levantar el servidor
python manage.py createsuperuser
python manage.py runserver
```

Abre `http://127.0.0.1:8000` para ver la tienda y `http://127.0.0.1:8000/admin` para el panel.

> En producción se configuran las variables de entorno `DJANGO_SECRET_KEY` y `DJANGO_DEBUG=0`.

## 📓 Bitácora

El avance del proyecto está documentado día a día en [`docs/bitacora/`](docs/bitacora/).

## 🗺️ Próximas mejoras

- Integración con una pasarela de pago real.
- Cálculo de envío por ciudad.
- Pruebas unitarias.

---

👤 **Jean Pierre Jiménez Bajaña** — Estudiante de Ingeniería de Software (UNEMI)
[LinkedIn](https://www.linkedin.com/in/jean-pierre-jimenez-baja%C3%B1a-3b704b456/) · [GitHub](https://github.com/pierrejj0)
