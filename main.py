# -*- coding: utf-8 -*-
import cv2
import numpy as np
from tkinter import filedialog
from ultralytics import YOLO
import customtkinter as ctk
from PIL import Image, ImageTk
from datetime import datetime

ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")

class TrafficSafetyApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Simulación académica - Asistente de Evasión Vial")
        self.geometry("1150x700")

        # Cargar Modelo de IA
        self.model = YOLO("yolov8n.pt") 
        self.target_classes = {0: 'Peaton', 2: 'Automovil', 3: 'Motocicleta', 5: 'Autobus', 7: 'Camion', 1: 'Bicicleta'}

        self.cap = None
        self.is_running = False
        self.after_id = None
        self.protocol("WM_DELETE_WINDOW", self.close_app)

        # Configuración del diseño (Grid)
        self.grid_columnconfigure(0, weight=3)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # --- PANEL IZQUIERDO: Video ---
        self.video_frame = ctk.CTkFrame(self)
        self.video_frame.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")
        
        self.video_label = ctk.CTkLabel(self.video_frame, text="Cargue un archivo o inicie la cámara")
        self.video_label.pack(expand=True, fill="both", padx=10, pady=10)

        # --- PANEL DERECHO: Controles y Alertas ---
        self.control_frame = ctk.CTkFrame(self)
        self.control_frame.grid(row=0, column=1, padx=10, pady=10, sticky="nsew")

        self.btn_cam = ctk.CTkButton(self.control_frame, text="Iniciar Cámara", command=self.start_camera)
        self.btn_cam.pack(fill="x", padx=10, pady=10)

        self.btn_video = ctk.CTkButton(self.control_frame, text="Cargar Video / Imagen", fg_color="green", command=self.load_file)
        self.btn_video.pack(fill="x", padx=10, pady=5)

        self.btn_stop = ctk.CTkButton(self.control_frame, text="Detener", fg_color="red", command=self.stop_stream)
        self.btn_stop.pack(fill="x", padx=10, pady=5)

        # Indicador de Estado General
        self.alert_box = ctk.CTkLabel(self.control_frame, text="SISTEMA NORMAL", font=("Arial", 16, "bold"), fg_color="green", text_color="white", height=45, corner_radius=8)
        self.alert_box.pack(fill="x", padx=10, pady=10)

        # --- NUEVO APARTADO: Indicador de Maniobra de Evasión ---
        self.evasion_label_title = ctk.CTkLabel(self.control_frame, text="MANIOBRA DE EMERGENCIA EN CURSO:", font=("Arial", 12, "bold"))
        self.evasion_label_title.pack(anchor="w", padx=10, pady=5)
        
        self.evasion_box = ctk.CTkLabel(self.control_frame, text="NINGUNA, RUTA DESPEJADA", font=("Arial", 18, "bold"), fg_color="#2B2B2B", text_color="#A0A0A0", height=60, corner_radius=8)
        self.evasion_box.pack(fill="x", padx=10, pady=5)

        # Registro de Eventos
        self.log_label = ctk.CTkLabel(self.control_frame, text="Registro de Eventos:", font=("Arial", 12, "bold"))
        self.log_label.pack(anchor="w", padx=10, pady=5)
        
        self.log_text = ctk.CTkTextbox(self.control_frame, width=250, height=250)
        self.log_text.pack(fill="both", expand=True, padx=10, pady=5)

    def start_camera(self):
        self.stop_stream()
        self.cap = cv2.VideoCapture(0)
        self.is_running = True
        self.update_frame()

    def load_file(self):
        self.stop_stream()
        file_path = filedialog.askopenfilename(filetypes=[("Archivos de Video/Imagen", "*.mp4 *.avi *.mkv *.jpg *.jpeg *.png")])
        if file_path:
            self.cap = cv2.VideoCapture(file_path)
            self.is_running = True
            self.update_frame()

    def close_app(self):
        self.stop_stream()
        self.destroy()

    def stop_stream(self):
        if self.after_id is not None:
            self.after_cancel(self.after_id)
            self.after_id = None
        self.is_running = False
        if self.cap:
            self.cap.release()
            self.cap = None
        self.video_label.configure(image="", text="Procesamiento Detenido")
        self.set_alert("NORMAL")
        self.set_evasion("NINGUNA, RUTA DESPEJADA")

    def set_alert(self, status, message="SISTEMA NORMAL"):
        if status == "PELIGRO":
            self.alert_box.configure(text=f"⚠️ {message}", fg_color="red")
        elif status == "PRECAUCIÓN":
            self.alert_box.configure(text=f"🔸 {message}", fg_color="orange")
        else:
            self.alert_box.configure(text="SISTEMA NORMAL", fg_color="green")

    def set_evasion(self, action):
        if action == "MOVER A LA IZQUIERDA":
            self.evasion_box.configure(text=f"⬅️ {action}", fg_color="#1F6AA5", text_color="white") # Azul informativo
        elif action == "MOVER A LA DERECHA":
            self.evasion_box.configure(text=f"➡️ {action}", fg_color="#1F6AA5", text_color="white")
        elif action == "FRENAR INMEDIATAMENTE":
            self.evasion_box.configure(text=f"🛑 {action}", fg_color="red", text_color="white")
        else:
            self.evasion_box.configure(text="NINGUNA, RUTA DESPEJADA", fg_color="#2B2B2B", text_color="#A0A0A0")

    def log_event(self, message):
        now = datetime.now().strftime("%H:%M:%S")
        self.log_text.insert("0.0", f"[{now}] {message}\n")

    def update_frame(self):
        self.after_id = None
        if self.is_running and self.cap:
            ret, frame = self.cap.read()
            if not ret:
                self.is_running = False
                self.cap.release()
                self.cap = None
                self.set_alert("PRECAUCIÓN", "FIN DE FUENTE / SIN IMAGEN")
                self.evasion_box.configure(text="SIN DATOS", fg_color="#2B2B2B")
                return

            # Etapa 2: Procesamiento (Estandarizar tamaño)
            frame = cv2.resize(frame, (800, 480))
            height, width, _ = frame.shape

            # Etapa 3: Detección
            results = self.model(frame, verbose=False)[0]

            # Definición geométrica de la zona de riesgo total (Trapecio)
            pts_total = np.array([[int(width*0.25), height], [int(width*0.40), int(height*0.55)], 
                                  [int(width*0.60), int(height*0.55)], [int(width*0.75), height]], np.int32)
            
            # Dibujar la zona de riesgo en pantalla (Línea amarilla base)
            cv2.polylines(frame, [pts_total], isClosed=True, color=(0, 255, 255), thickness=1)

            danger_detected = False
            caution_detected = False
            alert_msg = ""
            
            # Listas para rastrear dónde están los riesgos altos
            objects_in_danger_zone = []

            for box in results.boxes:
                cls_id = int(box.cls[0])
                conf = float(box.conf[0])

                if cls_id in self.target_classes and conf > 0.4:
                    label = self.target_classes[cls_id]
                    x1, y1, x2, y2 = map(int, box.xyxy[0])
                    cx = int((x1 + x2) / 2)
                    cy = int(y2) # Base del objeto

                    # Verificar si está dentro de la zona de riesgo general
                    inside_zone = cv2.pointPolygonTest(pts_total, (cx, cy), False)

                    if inside_zone >= 0:
                        danger_detected = True
                        color = (0, 0, 255) # Rojo
                        
                        # Guardamos la posición X (para saber lado) y Y (para saber cercanía/prioridad)
                        objects_in_danger_zone.append({'label': label, 'cx': cx, 'cy': cy})
                    else:
                        color = (0, 255, 0) # Verde por defecto
                        # Evaluar precaución (cercano a los lados)
                        if cy > int(height * 0.55) and (cx > int(width*0.15) and cx < int(width*0.85)):
                            color = (0, 165, 255) # Naranja
                            caution_detected = True
                            if not danger_detected:
                                label_tilde = label.replace("Peaton", "Peatón").replace("Autobus", "Autobús").replace("Automovil", "Automóvil").replace("Camion", "Camión")
                                alert_msg = f"{label_tilde} cercano"

                    cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
                    cv2.putText(frame, f"{label} {conf:.2f}", (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)

            # --- LÓGICA DE EVALUACIÓN DE EVASIÓN Y PRIORIDAD ---
            maniobra = "NINGUNA, RUTA DESPEJADA"
            
            if danger_detected and objects_in_danger_zone:
                # REGLA DE PRIORIDAD: Ordenar por 'cy' de mayor a menor (los valores de Y más altos están más abajo, es decir, MÁS CERCA del parachoques)
                objects_in_danger_zone.sort(key=lambda k: k['cy'], reverse=True)
                
                # Tomamos el objeto más peligroso (el más cercano)
                objeto_critico = objects_in_danger_zone[0]
                label_critico = objeto_critico['label'].replace("Peaton", "Peatón").replace("Autobus", "Autobús").replace("Automovil", "Automóvil").replace("Camion", "Camión")
                
                alert_msg = f"{label_critico} en trayectoria"
                
                # El centro de la pantalla es width / 2 (400 píxeles)
                centro_pantalla = width // 2
                
                # Si hay más de un objeto bloqueando diferentes lados, la sugerencia más segura es frenar.
                # También si el objeto está críticamente cerca (por ejemplo, en el último 15% inferior de la pantalla)
                if len(objects_in_danger_zone) > 1 and abs(objects_in_danger_zone[0]['cx'] - objects_in_danger_zone[1]['cx']) > 100:
                    maniobra = "FRENAR INMEDIATAMENTE"
                elif objeto_critico['cy'] > int(height * 0.85): 
                    maniobra = "FRENAR INMEDIATAMENTE"
                # Si está a la derecha del centro, esquivar a la izquierda
                elif objeto_critico['cx'] > centro_pantalla:
                    maniobra = "MOVER A LA IZQUIERDA"
                # Si está a la izquierda del centro, esquivar a la derecha
                else:
                    maniobra = "MOVER A LA DERECHA"
                
                self.log_event(f"CRÍTICO: {label_critico}. Acción: {maniobra}")

            # --- ACTUALIZAR INTERFAZ ---
            if danger_detected:
                self.set_alert("PELIGRO", alert_msg.upper())
                self.set_evasion(maniobra)
            elif caution_detected:
                self.set_alert("PRECAUCIÓN", alert_msg.upper())
                self.set_evasion("NINGUNA, RUTA DESPEJADA")
            else:
                self.set_alert("NORMAL")
                self.set_evasion("NINGUNA, RUTA DESPEJADA")

            # Renderizado en pantalla
            cv2_im = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            img = Image.fromarray(cv2_im)
            img_tk = ImageTk.PhotoImage(image=img)

            self.video_label.configure(image=img_tk, text="")
            self.video_label.image = img_tk

            self.after_id = self.after(10, self.update_frame)

if __name__ == "__main__":
    app = TrafficSafetyApp()
    app.mainloop()
