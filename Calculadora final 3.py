import customtkinter as ctk
import requests
import threading
import urllib3
from geopy.geocoders import Nominatim

# --- CONFIGURACIÓN INICIAL ---
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

# --- 1. LÓGICA (BACKEND) ---
class CalculadoraSolarBackend:
    def __init__(self, eficiencia_panel, performance_ratio):
        self.eficiencia = eficiencia_panel
        self.pr = performance_ratio

    def calcular(self, area, horas_sol_pico):
        potencia_instalada_wp = area * 1000 * self.eficiencia
        energia_diaria_bruta = potencia_instalada_wp * horas_sol_pico
        energia_diaria_neta = energia_diaria_bruta * self.pr

        return {
            "diaria_kwh": round(energia_diaria_neta / 1000, 2),
            "mensual_kwh": round((energia_diaria_neta / 1000) * 30, 2),
            "potencia_wp": round(potencia_instalada_wp, 2)
        }

    def clasificar_zona(self, hsp):
        if hsp < 3.5:
            return "POTENCIAL BAJO", "#cf6679", "☁️"
        elif 3.5 <= hsp < 4.5:
            return "POTENCIAL MODERADO", "#ffb74d", "⛅"
        elif 4.5 <= hsp < 5.5:
            return "BUEN POTENCIAL", "#ffd54f", "☀️"
        else:
            return "EXCELENTE ZONA", "#4caf50", "🌟"

def obtener_nombre_ciudad(lat, lon):
    try:
        geolocator = Nominatim(user_agent="solar_app_pro_v10")
        location = geolocator.reverse(f"{lat}, {lon}", language='es')
        if location: return location.address
        return "Ubicación Desconocida"
    except:
        return "Sin datos de mapa"

def obtener_horas_sol_nasa(lat, lon):
    url = "https://power.larc.nasa.gov/api/temporal/climatology/point"
    params = {"parameters": "ALLSKY_SFC_SW_DWN", "community": "RE", "longitude": lon, "latitude": lat, "format": "JSON"}
    try:
        response = requests.get(url, params=params, verify=False, timeout=20)
        data = response.json()
        val = data['properties']['parameter']['ALLSKY_SFC_SW_DWN']['ANN']
        return val if val != -999 else None
    except:
        return None

# --- 2. INTERFAZ GRÁFICA ---
class AppSolar(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("SolarMaster Pro - Engineering Suite")
        self.geometry("1000x700")
        self.resizable(False, False)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        self.entry_widgets = []
        
        # Variable para controlar si la info es visible o no
        self.info_visible = False

        # PANEL IZQUIERDO
        self.frame_left = ctk.CTkFrame(self, width=300, corner_radius=0)
        self.frame_left.grid(row=0, column=0, sticky="nswe")
        
        self.lbl_app_title = ctk.CTkLabel(self.frame_left, text="DATOS DEL SITIO", font=("Roboto", 20, "bold"))
        self.lbl_app_title.pack(pady=(30, 20), padx=20)

        # Inputs
        self.crear_input("Latitud (Decimal)", "entry_lat")
        self.crear_input("Longitud (Decimal)", "entry_lon")
        ctk.CTkFrame(self.frame_left, height=2, fg_color="gray30").pack(fill="x", padx=30, pady=15)
        self.crear_input("Área en Techo (m²)", "entry_area")
        self.crear_input("Eficiencia Panel (%)", "entry_eff_panel", "21")
        self.crear_input("Eficiencia del Sistema (%)", "entry_pr", "75")

        self.configurar_saltos_enter()
        
        # --- BOTÓN DE CÁLCULO ---
        self.btn_calcular = ctk.CTkButton(self.frame_left, text="CALCULAR AHORA ➤", 
                                          height=45, font=("Roboto", 14, "bold"),
                                          fg_color="#1a73e8", hover_color="#0d47a1",
                                          command=self.iniciar_calculo)
        self.btn_calcular.pack(pady=(30, 10), padx=20, fill="x")

        # --- SISTEMA DE INFORMACIÓN (TOGGLE) ---
        
        # 1. El Botón Circular "!"
        # Creamos un botón cuadrado con radio alto para que parezca círculo
        self.btn_info_toggle = ctk.CTkButton(self.frame_left, text="!", width=40, height=40,
                                             corner_radius=20, # Radio = Mitad del ancho hace un círculo
                                             font=("Arial", 20, "bold"),
                                             fg_color="#333333", hover_color="#555555",
                                             command=self.toggle_info_panel)
        # Lo ponemos abajo a la izquierda
        self.btn_info_toggle.pack(side="bottom", anchor="w", padx=20, pady=20)
        
        # 2. El Panel de Información (Inicialmente oculto, no hacemos pack)
        self.frame_info = ctk.CTkFrame(self.frame_left, fg_color="#232323")
        
        # Contenido del panel
        ctk.CTkLabel(self.frame_info, text="METODOLOGÍA DE CÁLCULO", anchor="w",
                     font=("Roboto", 10, "bold"), text_color="#aaaaaa").pack(fill="x", padx=10, pady=(10, 2))
        
        ctk.CTkLabel(self.frame_info, text="E = Potencia × HSP × Efic.", anchor="w",
                                        font=("Consolas", 12, "bold"), text_color="#4fc3f7").pack(fill="x", padx=10, pady=(0, 5))

        ctk.CTkLabel(self.frame_info, text="*Datos satelitales NASA POWER\n*Geolocalización OpenStreetMap", anchor="w", justify="left",
                     font=("Arial", 9), text_color="gray").pack(fill="x", padx=10, pady=(0, 10))


        # PANEL DERECHO
        self.frame_right = ctk.CTkFrame(self, fg_color="#1e1e1e", corner_radius=0)
        self.frame_right.grid(row=0, column=1, sticky="nswe")
        self.lbl_welcome = ctk.CTkLabel(self.frame_right, text="Ingrese coordenadas y área\npara analizar el potencial solar.",
                                        font=("Roboto", 16), text_color="gray")
        self.lbl_welcome.place(relx=0.5, rely=0.5, anchor="center")
        self.lbl_loading = None

    def toggle_info_panel(self):
        """Muestra u oculta el panel de información"""
        if self.info_visible:
            # Si está visible, lo ocultamos
            self.frame_info.pack_forget()
            self.btn_info_toggle.configure(fg_color="#333333", text="!") # Volver a gris
            self.info_visible = False
        else:
            # Si está oculto, lo mostramos (ANTES del botón toggle)
            self.frame_info.pack(side="bottom", fill="x", padx=15, pady=(0, 10), before=self.btn_info_toggle)
            self.btn_info_toggle.configure(fg_color="#1a73e8", text="✕") # Azul y X para cerrar
            self.info_visible = True

    def crear_input(self, texto, variable_name, default_val=""):
        ctk.CTkLabel(self.frame_left, text=texto, anchor="w", font=("Roboto", 12)).pack(fill="x", padx=25, pady=(5, 0))
        entry = ctk.CTkEntry(self.frame_left, height=30, border_color="#3E454A")
        if default_val: entry.insert(0, default_val)
        entry.pack(fill="x", padx=25, pady=(2, 8))
        setattr(self, variable_name, entry)
        self.entry_widgets.append(entry)

    def configurar_saltos_enter(self):
        for i in range(len(self.entry_widgets)):
            if i < len(self.entry_widgets) - 1:
                siguiente = self.entry_widgets[i+1]
                self.entry_widgets[i].bind("<Return>", lambda e, t=siguiente: t.focus())
            else:
                self.entry_widgets[i].bind("<Return>", lambda e: self.iniciar_calculo())

    def iniciar_calculo(self):
        for widget in self.frame_right.winfo_children(): widget.destroy()
        self.lbl_loading = ctk.CTkLabel(self.frame_right, text="🛰️ ANALIZANDO RADIACIÓN...", font=("Roboto", 16))
        self.lbl_loading.place(relx=0.5, rely=0.5, anchor="center")
        self.btn_calcular.configure(state="disabled")
        threading.Thread(target=self.procesar_datos).start()

    def tarjeta_resultado(self, parent, titulo, valor, unidad, color_txt="#ffffff"):
        card = ctk.CTkFrame(parent, fg_color="#2b2b2b", corner_radius=10)
        card.pack(fill="x", pady=8, padx=10)
        ctk.CTkLabel(card, text=titulo, font=("Arial", 11, "bold"), text_color="gray").pack(anchor="w", padx=15, pady=(10, 0))
        ctk.CTkLabel(card, text=f"{valor} {unidad}", font=("Roboto", 24, "bold"), text_color=color_txt).pack(anchor="w", padx=15, pady=(0, 10))

    def procesar_datos(self):
        try:
            lat = float(self.entry_lat.get())
            lon = float(self.entry_lon.get())
            area = float(self.entry_area.get())
            eff_p = float(self.entry_eff_panel.get()) / 100
            pr = float(self.entry_pr.get()) / 100

            hsp = obtener_horas_sol_nasa(lat, lon)
            nombre_lugar = obtener_nombre_ciudad(lat, lon)

            if hsp:
                calc = CalculadoraSolarBackend(eff_p, pr)
                res = calc.calcular(area, hsp)
                txt_calif, color_calif, emoji = calc.clasificar_zona(hsp)

                self.lbl_loading.destroy()

                header = ctk.CTkFrame(self.frame_right, fg_color="transparent")
                header.pack(fill="x", padx=30, pady=(40, 10))
                ctk.CTkLabel(header, text="ANÁLISIS DE GENERACIÓN", font=("Roboto", 20, "bold")).pack(anchor="w")
                ctk.CTkLabel(header, text=f"📍 {nombre_lugar}", font=("Roboto", 13), text_color="#aaaaaa").pack(anchor="w")

                banner = ctk.CTkFrame(self.frame_right, fg_color=color_calif, height=120)
                banner.pack(fill="x", padx=30, pady=10)
                ctk.CTkLabel(banner, text=f"{emoji} {txt_calif}", text_color="#212121", font=("Roboto", 18, "bold")).pack(pady=(10, 0))
                ctk.CTkLabel(banner, text=f"Irradiancia: {hsp} kWh/m²/día", text_color="#212121", font=("Roboto", 14)).pack(pady=(5, 0))
                ctk.CTkLabel(banner, text=f"Horas Sol Pico: {hsp} h/día", text_color="#212121", font=("Roboto", 14, "bold")).pack(pady=(0, 10))

                results_container = ctk.CTkFrame(self.frame_right, fg_color="transparent")
                results_container.pack(fill="both", expand=True, padx=30, pady=10)

                self.tarjeta_resultado(results_container, "POTENCIA PICO SISTEMA", res['potencia_wp'], "Wp", "#29b6f6")
                self.tarjeta_resultado(results_container, "ENERGÍA DIARIA ESTIMADA", res['diaria_kwh'], "kWh", "#ffffff")
                self.tarjeta_resultado(results_container, "ENERGÍA MENSUAL", res['mensual_kwh'], "kWh", "#66bb6a")

                ctk.CTkLabel(self.frame_right, text="Fuente: NASA POWER Project (30 años históricos)", font=("Arial", 10), text_color="#555555").pack(side="bottom", pady=20)
            else:
                self.lbl_loading.configure(text="⚠️ Sin datos satelitales.", text_color="orange")

        except ValueError:
            self.lbl_loading.configure(text="❌ Error en los números.", text_color="red")
        except Exception as e:
            self.lbl_loading.configure(text=f"Error: {e}", text_color="red")
        finally:
            self.btn_calcular.configure(state="normal")

if __name__ == "__main__":
    app = AppSolar()
    app.mainloop()