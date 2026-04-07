import os
import xml.etree.ElementTree as ET
import shutil
import unicodedata
import tkinter as tk
from tkinter import filedialog, messagebox

def limpiar_texto(texto):
    texto = unicodedata.normalize('NFKD', texto).encode('ascii', 'ignore').decode('utf-8')
    texto = texto.replace(" ", "_").replace("/", "").replace("\\", "")
    return texto

def procesar():
    ruta_principal = entrada_origen.get()
    ruta_destino = entrada_destino.get()

    if not ruta_principal or not ruta_destino:
        messagebox.showerror("Error", "Selecciona ambas rutas")
        return

    os.makedirs(ruta_destino, exist_ok=True)

    for carpeta in os.listdir(ruta_principal):
        ruta_carpeta = os.path.join(ruta_principal, carpeta)

        if os.path.isdir(ruta_carpeta):
            xml_file = None
            pdf_file = None

            for archivo in os.listdir(ruta_carpeta):
                if archivo.endswith(".xml"):
                    xml_file = archivo
                elif archivo.endswith(".pdf"):
                    pdf_file = archivo

            if xml_file and pdf_file:
                ruta_xml = os.path.join(ruta_carpeta, xml_file)
                ruta_pdf = os.path.join(ruta_carpeta, pdf_file)

                try:
                    tree = ET.parse(ruta_xml)
                    root = tree.getroot()

                    ns = {
                        'cbc': 'urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2'
                    }

                    nombre = root.find('.//cbc:RegistrationName', ns)
                    factura = root.find('.//cbc:ParentDocumentID', ns)

                    if nombre is not None and factura is not None:
                        nombre_texto = limpiar_texto(nombre.text.strip())
                        factura_texto = limpiar_texto(factura.text.strip())

                        nuevo_nombre = f"{nombre_texto}-{factura_texto}.pdf"
                        ruta_final = os.path.join(ruta_destino, nuevo_nombre)

                        contador = 1
                        while os.path.exists(ruta_final):
                            nuevo_nombre = f"{nombre_texto}-{factura_texto}_{contador}.pdf"
                            ruta_final = os.path.join(ruta_destino, nuevo_nombre)
                            contador += 1

                        shutil.move(ruta_pdf, ruta_final)

                except Exception as e:
                    print(f"Error: {e}")

    messagebox.showinfo("Listo", "Proceso terminado ✅")

def seleccionar_origen():
    carpeta = filedialog.askdirectory()
    entrada_origen.delete(0, tk.END)
    entrada_origen.insert(0, carpeta)

def seleccionar_destino():
    carpeta = filedialog.askdirectory()
    entrada_destino.delete(0, tk.END)
    entrada_destino.insert(0, carpeta)

# INTERFAZ
ventana = tk.Tk()
ventana.title("Renombrar Facturas")

tk.Label(ventana, text="Carpeta origen:").pack()
entrada_origen = tk.Entry(ventana, width=50)
entrada_origen.pack()
tk.Button(ventana, text="Seleccionar", command=seleccionar_origen).pack()

tk.Label(ventana, text="Carpeta destino:").pack()
entrada_destino = tk.Entry(ventana, width=50)
entrada_destino.pack()
tk.Button(ventana, text="Seleccionar", command=seleccionar_destino).pack()

tk.Button(ventana, text="Procesar", command=procesar, bg="green", fg="white").pack(pady=10)

ventana.mainloop()