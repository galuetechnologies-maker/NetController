"""
PANTALLA DE BLOQUEO VISUAL - NetController
Ubicación: C:\\NetController\\pantalla_bloqueo.py
"""
import tkinter as tk
from PIL import Image, ImageTk
import os

RUTA_CUSTOM = r"C:\NetController\fondo_custom.jpg"
RUTA_DEFAULT = r"C:\NetController\fondo.jpg"
RUTA_MENSAJE = r"C:\NetController\mensaje.txt"

root = tk.Tk()
# Ocultar bordes, hacerla pantalla completa y por encima de todo
root.attributes('-fullscreen', True)
root.attributes('-topmost', True)
root.config(cursor="none")

# 1. Priorizar la imagen personalizada si existe
ruta_img = RUTA_CUSTOM if os.path.exists(RUTA_CUSTOM) else RUTA_DEFAULT

try:
    img = Image.open(ruta_img)
    # Ajustar tamaño a la resolución de la pantalla
    img = img.resize((root.winfo_screenwidth(), root.winfo_screenheight()), Image.Resampling.LANCZOS)
    photo = ImageTk.PhotoImage(img)
    lbl_bg = tk.Label(root, image=photo, bg="black")
    lbl_bg.place(x=0, y=0, relwidth=1, relheight=1)
except Exception as e:
    # Fallback de seguridad por si no hay imagen
    root.config(bg="black")
    lbl_bg = tk.Label(root, text="EQUIPO BLOQUEADO", fg="white", bg="black", font=("Segoe UI", 50, "bold"))
    lbl_bg.place(relx=0.5, rely=0.5, anchor="center")

# 2. Cargar y mostrar el mensaje del profesor (si existe)
if os.path.exists(RUTA_MENSAJE):
    try:
        with open(RUTA_MENSAJE, "r", encoding="utf-8") as f:
            mensaje_texto = f.read().strip()
            
        if mensaje_texto:
            # Creamos una etiqueta destacada en la parte inferior de la pantalla
            lbl_msg = tk.Label(root, text=mensaje_texto, fg="white", bg="#da3633", 
                               font=("Segoe UI", 24, "bold"), padx=30, pady=15, 
                               relief="ridge", borderwidth=4)
            lbl_msg.place(relx=0.5, rely=0.85, anchor="center")
    except Exception:
        pass

# Evitar que cierren la ventana con atajos convencionales
def ignorar_cierre():
    pass
root.protocol("WM_DELETE_WINDOW", ignorar_cierre)

# Mantenerla siempre al frente (bucle para forzar el foco)
def mantener_frente():
    root.lift()
    root.attributes('-topmost', True)
    root.after(1000, mantener_frente)

mantener_frente()
root.mainloop()