# Carro robot con visión computacional

Proyecto universitario sobre un carro robot con visión computacional que utiliza como base YOLOv8 para reconocer peatones, motos, ciclistas y carros dentro del tránsito y tomar decisiones en base a ello.

Prototipo académico de Inteligencia Artificial Aplicada, Universidad de Lima, Grupo 02 (2026). ODS 9: Industria, innovación e infraestructura.

## Descripción

Detección de peatones, automóviles, motocicletas, autobuses, camiones y bicicletas mediante YOLOv8 y OpenCV. Interfaz gráfica con CustomTkinter, alertas por zonas y registro de eventos.

## Instalación y ejecución

Se recomienda Python 3.11 en un equipo con entorno gráfico y acceso a internet para descargar los pesos de YOLOv8 en el primer inicio.

```bash
python -m venv .venv
```

En Windows (PowerShell): `.\.venv\Scripts\Activate.ps1`. En Linux/macOS: `source .venv/bin/activate`.

```bash
python -m pip install -r requirements.txt
python main.py
```

Selecciona la cámara o carga un video/imagen local. Usa Detener para finalizar el procesamiento.

## Cómo se desarrolló

<!-- Completar con la explicación personal del desarrollo, decisiones y pruebas. -->

## Arquitectura y metodología

<!-- Añadir diagramas y explicar las etapas del algoritmo. -->

## Resultados

<!-- Añadir capturas, pruebas y resultados propios. -->

## Limitaciones

Simulación educativa: no controla motores ni frenos. El trapecio es fijo y la posición vertical es una aproximación, no una medición de distancia. El umbral original es superior a 0.4. El código original no implementa el módulo de anomalías descrito en el prompt del informe. Las maniobras son ilustrativas y no deben utilizarse para conducir. No se ha validado la ejecución gráfica ni la inferencia en este entorno.

## Créditos

Proyecto grupal: Joseline Huaman, Mateo Nuñez, Gabriela Rayme y Juan Diego Russo Cami.
