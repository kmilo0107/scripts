import os
import xml.etree.ElementTree as ET
import shutil
import unicodedata

ruta_principal = "/Users/camiloandresavilespulido/Desktop/facturas compras 2 marzo"
ruta_destino = "/Users/camiloandresavilespulido/Desktop/facturas renombradas"

# Crear carpeta destino si no existe
os.makedirs(ruta_destino, exist_ok=True)

def limpiar_texto(texto):
    # Quitar tildes
    texto = unicodedata.normalize('NFKD', texto).encode('ascii', 'ignore').decode('utf-8')
    # Reemplazos seguros
    texto = texto.replace(" ", "_").replace("/", "").replace("\\", "")
    return texto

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
                    
                    # Evitar sobrescribir archivos
                    contador = 1
                    base_nombre = nuevo_nombre
                    
                    while os.path.exists(ruta_final):
                        nuevo_nombre = f"{nombre_texto}-{factura_texto}_{contador}.pdf"
                        ruta_final = os.path.join(ruta_destino, nuevo_nombre)
                        contador += 1
                    
                    shutil.move(ruta_pdf, ruta_final)
                    print(f"✔ Movido: {nuevo_nombre}")
                
                else:
                    print(f"⚠ Datos no encontrados en: {carpeta}")
            
            except Exception as e:
                print(f"❌ Error en {carpeta}: {e}")
        
        else:
            print(f"⚠ Carpeta incompleta: {carpeta}")