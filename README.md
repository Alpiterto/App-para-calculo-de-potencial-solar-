# ☀️ SolarMaster Pro: Photovoltaic Potential Analyzer

![Python](https://img.shields.io/badge/Python-3.x-blue)
![API](https://img.shields.io/badge/API-NASA%20POWER-orange)
![GUI](https://img.shields.io/badge/GUI-CustomTkinter-007ACC)

**[English]**
A professional engineering tool designed to estimate the energy generation potential of photovoltaic systems at any specific location. By integrating the **NASA POWER API** and **OpenStreetMap (Nominatim)**, the application retrieves real-time satellite climatology data (Solar Irradiance/Peak Sun Hours) to perform accurate energy forecasting based on panel efficiency and area.

**[Español]**
Una herramienta de ingeniería profesional diseñada para estimar el potencial de generación de energía de sistemas fotovoltaicos en cualquier ubicación específica. Mediante la integración de la **API NASA POWER** y **OpenStreetMap (Nominatim)**, la aplicación recupera datos climatológicos satelitales en tiempo real (Irradiancia Solar/Horas Sol Pico) para realizar pronósticos de energía precisos basados en la eficiencia del panel y el área disponible.

---

## ⚡ Key Features / Características Principales

### 🇬🇧 English
* **Satellite Integration:** Connects automatically to NASA's satellite database to fetch the Annual Average Irradiance (ALLSKY_SFC_SW_DWN) for the exact coordinates provided.
* **Reverse Geocoding:** Uses `geopy` to identify the city/location name from raw latitude/longitude inputs.
* **Smart Calculation Engine:**
    * Calculates **Peak Power ($W_p$)** based on roof area and panel efficiency.
    * Estimates **Daily & Monthly Generation ($kWh$)** applying a Performance Ratio (PR).
    * Classifies the location potential (Low to Excellent) with visual indicators.
* **Responsive UI:** Built with **CustomTkinter** and **Threading**, ensuring the interface remains fluid while fetching data from the internet.

### 🇪🇸 Español
* **Integración Satelital:** Se conecta automáticamente a la base de datos satelital de la NASA para obtener la Irradiancia Promedio Anual para las coordenadas exactas proporcionadas.
* **Geocodificación Inversa:** Utiliza `geopy` para identificar el nombre de la ciudad/ubicación a partir de la latitud/longitud.
* **Motor de Cálculo Inteligente:**
    * Calcula la **Potencia Pico ($W_p$)** basada en el área del techo y la eficiencia del panel.
    * Estima la **Generación Diaria y Mensual ($kWh$)** aplicando un Performance Ratio (PR).
    * Clasifica el potencial de la ubicación (Bajo a Excelente) con indicadores visuales.
* **Interfaz Responsiva:** Construida con **CustomTkinter** y **Threading**, asegurando que la interfaz no se congele mientras descarga datos de internet.

---

## 🛠️ Requirements / Requisitos

* Internet connection (to fetch NASA & Map data).
* Python 3.x

---

## 📦 Installation / Instalación

1.  **Clone the repository:**
    ```bash
    git clone [https://github.com/TU_USUARIO/SolarMaster-Pro.git](https://github.com/TU_USUARIO/SolarMaster-Pro.git)
    cd SolarMaster-Pro
    ```

2.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

3.  **Run the application:**
    ```bash
    python main.py
    ```

---

## 🖼️ Preview

*(<img width="1015" height="716" alt="image" src="https://github.com/user-attachments/assets/2cce18ee-e3e1-4103-abd5-db9270a22249" />
)*

---

**Author:** [Angel Torres]
**Data Source:** NASA Prediction of Worldwide Energy Resources (POWER) Project.
