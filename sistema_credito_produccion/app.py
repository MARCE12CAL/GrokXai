import os
import json
import traceback
import shutil
import time
from datetime import datetime
from pathlib import Path

from flask import Flask, render_template, request, jsonify, send_file
from werkzeug.utils import secure_filename
import pandas as pd

from grok_client import GrokModel, list_available_models
from config import (
    GROK_API_KEY,
    UPLOAD_FOLDER,
    OUTPUT_FOLDER,
    TEMP_FOLDER,
    MAX_CONTENT_LENGTH,
    PROMPT_FILE,
    CONFIG_FILE,
    DEFAULT_MODEL,
    GROK_MODELS,
    MAX_CHARS_PER_BATCH,
    FILES_PER_BATCH_DIVISOR,
    DEBUG,
    HOST,
    PORT
)
from prompt_config import get_default_prompt

# ============================================================================
# CONFIGURACIÓN DE LA APLICACIÓN
# ============================================================================

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = MAX_CONTENT_LENGTH
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['OUTPUT_FOLDER'] = OUTPUT_FOLDER
app.config['TEMP_FOLDER'] = TEMP_FOLDER

# Crear carpetas necesarias
for folder in [app.config['UPLOAD_FOLDER'], app.config['OUTPUT_FOLDER'], app.config['TEMP_FOLDER']]:
    os.makedirs(folder, exist_ok=True)


# ============================================================================
# FUNCIONES AUXILIARES
# ============================================================================

def eliminar_carpeta_segura(ruta, reintentos=3, espera=0.5):
    """Elimina una carpeta de forma segura con reintentos (compatible con Windows)"""
    for intento in range(reintentos):
        try:
            if os.path.exists(ruta):
                time.sleep(espera)
                shutil.rmtree(ruta)
            return True
        except PermissionError:
            if intento < reintentos - 1:
                try:
                    for filename in os.listdir(ruta):
                        file_path = os.path.join(ruta, filename)
                        try:
                            if os.path.isfile(file_path):
                                os.unlink(file_path)
                        except Exception as e:
                            print(f"Error al eliminar {file_path}: {e}")
                except Exception as e:
                    print(f"Error limpiando carpeta {ruta}: {e}")
                time.sleep(espera)
            else:
                print(f"No se pudo eliminar completamente {ruta} después de {reintentos} intentos")
                return False
        except Exception as e:
            print(f"Error eliminando {ruta}: {e}")
            return False
    return True


def obtener_modelo_disponible():
    """Retorna el modelo configurado de Grok"""
    try:
        print("\n" + "="*80)
        print("GROK API CONFIGURATION (x.AI)")
        print("="*80)
        
        modelo_usado = DEFAULT_MODEL
        print(f"Model: {modelo_usado}")
        print(f"Available models: {', '.join(GROK_MODELS)}")
        print(f"Context window: 128K tokens")
        print(f"API: Direct x.AI connection")
        print("="*80 + "\n")
        
        return modelo_usado, GROK_MODELS
        
    except Exception as e:
        print(f"Error configuring Grok: {str(e)}")
        print("="*80 + "\n")
        return None, []


def extraer_texto_excel(excel_path):
    """
    Extrae texto de un archivo Excel directamente
    SIN necesidad de convertir a PDF (evita problemas de compilación)
    """
    try:
        # Leer todas las hojas del Excel
        xl_file = pd.ExcelFile(excel_path)
        
        texto_completo = f"\n\n{'='*80}\nARCHIVO: {os.path.basename(excel_path)}\n{'='*80}\n\n"
        
        for sheet_name in xl_file.sheet_names:
            df = pd.read_excel(excel_path, sheet_name=sheet_name)
            
            texto_completo += f"\n--- Hoja: {sheet_name} ---\n"
            
            # Convertir DataFrame a texto estructurado
            texto_completo += df.to_string(index=False, na_rep='') + "\n"
        
        return texto_completo
        
    except Exception as e:
        print(f"Error extrayendo texto de {excel_path}: {str(e)}")
        return f"\n\n[Error al leer archivo: {os.path.basename(excel_path)}]\n\n"


# FUNCIONES DE MANEJO DE PROMPT

# FUNCIONES DE MANEJO DE PROMPT

def save_prompt(prompt_text):
    """Guardar prompt en archivo de texto"""
    try:
        # Eliminar si existe como directorio
        if os.path.exists(PROMPT_FILE):
            if os.path.isdir(PROMPT_FILE):
                try:
                    os.rmdir(PROMPT_FILE)
                except:
                    pass
        
        with open(PROMPT_FILE, 'w', encoding='utf-8') as f:
            f.write(prompt_text)
    except Exception as e:
        print(f"Warning: No se pudo guardar prompt - {e}")


def load_prompt():
    """Cargar prompt desde archivo o retornar el predeterminado"""
    try:
        if os.path.exists(PROMPT_FILE) and os.path.isfile(PROMPT_FILE):
            with open(PROMPT_FILE, 'r', encoding='utf-8') as f:
                return f.read()
    except:
        pass
    return get_default_prompt()


# Inicializar prompt predeterminado (con manejo de errores)
try:
    save_prompt(get_default_prompt())
except Exception as e:
    print(f"Warning: No se pudo inicializar prompt - {e}")


def load_prompt():
    """Cargar prompt desde archivo o retornar el predeterminado"""
    if os.path.exists(PROMPT_FILE):
        with open(PROMPT_FILE, 'r', encoding='utf-8') as f:
            return f.read()
    return get_default_prompt()


# Inicializar prompt predeterminado
save_prompt(get_default_prompt())


# ============================================================================
# RUTAS DE LA APLICACIÓN
# ============================================================================

@app.route('/')
def index():
    """Página principal"""
    return render_template('index.html')


@app.route('/api/prompt', methods=['GET', 'POST'])
def manage_prompt():
    """Gestionar prompt (GET: obtener, POST: actualizar)"""
    if request.method == 'GET':
        return jsonify({'prompt': load_prompt()})
    else:
        data = request.json
        save_prompt(data.get('prompt', get_default_prompt()))
        return jsonify({'success': True, 'message': 'Prompt actualizado correctamente'})


@app.route('/api/crear-config', methods=['POST'])
def crear_config():
    """Crear configuración escaneando carpetas en busca de archivos Excel"""
    try:
        data = request.json
        carpetas = data.get('carpetas', [])
        
        config = {
            'carpetas': carpetas,
            'fecha_creacion': datetime.now().isoformat(),
            'archivos_encontrados': []
        }
        
        # Buscar archivos Excel en las carpetas
        for carpeta in carpetas:
            if os.path.exists(carpeta):
                for root, dirs, files in os.walk(carpeta):
                    for file in files:
                        if file.endswith(('.xlsx', '.xls')):
                            config['archivos_encontrados'].append(os.path.join(root, file))
        
        # Eliminar config.json si existe como directorio
        if os.path.exists(CONFIG_FILE) and os.path.isdir(CONFIG_FILE):
            try:
                os.rmdir(CONFIG_FILE)
            except:
                pass
        
        with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
            json.dump(config, f, ensure_ascii=False, indent=2)
        
        return jsonify({
            'success': True, 
            'message': f'Configuración creada. {len(config["archivos_encontrados"])} archivos Excel encontrados.',
            'archivos': len(config['archivos_encontrados'])
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500






@app.route('/api/procesar', methods=['POST'])
def procesar_archivos():
    """
    Procesar archivos Excel y extraer datos con Grok (Gemini AI)
    VERSIÓN OPTIMIZADA: Extrae texto directamente del Excel sin conversión a PDF
    """
    try:
        # Leer configuración
        if not os.path.exists(CONFIG_FILE):
            return jsonify({'success': False, 'error': 'No hay configuración. Crea una primero.'}), 400
        
        with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
            config = json.load(f)
        
        archivos_excel = config.get('archivos_encontrados', [])
        
        if not archivos_excel:
            return jsonify({'success': False, 'error': 'No se encontraron archivos Excel'}), 400
        
        # Extraer texto directamente de los Excel
        print("\nExtrayendo texto de archivos Excel...")
        textos_archivos = []
        
        for i, excel_file in enumerate(archivos_excel):
            try:
                texto = extraer_texto_excel(excel_file)
                textos_archivos.append(texto)
                print(f"  [{i+1}/{len(archivos_excel)}] Extraído: {os.path.basename(excel_file)}")
            except Exception as e:
                print(f"  Error extrayendo {excel_file}: {str(e)}")
                textos_archivos.append(f"\n\n[Error al leer archivo: {os.path.basename(excel_file)}]\n\n")
        
        if not textos_archivos:
            return jsonify({'success': False, 'error': 'No se pudo extraer texto de los archivos'}), 400
        
        # Obtener prompt actual
        prompt = load_prompt()
        
        # Obtener modelo de Grok
        modelo_usado, modelos_disponibles = obtener_modelo_disponible()
        
        if not modelo_usado:
            return jsonify({
                'success': False,
                'error': 'No se pudo configurar el modelo de Grok. Verifica la configuración.'
            }), 500
        
        # Crear instancia del modelo Grok
        model = GrokModel(modelo_usado, GROK_API_KEY)
        print(f"Procesando con Grok - Modelo: {modelo_usado}")
        
        # Combinar todo el texto
        texto_completo = "\n\n".join(textos_archivos)
        
        # Dividir en lotes si es muy largo
        if len(texto_completo) > MAX_CHARS_PER_BATCH:
            print(f"\nTexto muy largo ({len(texto_completo)} chars), procesando por lotes...")
            response_text = ""
            num_archivos_por_lote = max(1, len(archivos_excel) // FILES_PER_BATCH_DIVISOR)
            
            for i in range(0, len(textos_archivos), num_archivos_por_lote):
                lote = textos_archivos[i:i+num_archivos_por_lote]
                texto_lote = "\n\n".join(lote)
                
                contenido = f"{prompt}\n\n{texto_lote}"
                
                try:
                    print(f"  Procesando lote {i // num_archivos_por_lote + 1}...")
                    response = model.generate_content(contenido)
                    response_text += response.text + "\n\n"
                except Exception as e:
                    print(f"  Error procesando lote {i}: {str(e)}")
                    response_text += f"\n\n[Error procesando lote {i}: {str(e)}]\n\n"
        else:
            # Procesar todo junto
            contenido = f"{prompt}\n\n{texto_completo}"
            
            try:
                print(f"\nProcesando {len(archivos_excel)} archivos con {modelo_usado}...")
                response = model.generate_content(contenido)
                response_text = response.text
                print("Procesamiento completado")
            except Exception as e:
                return jsonify({
                    'success': False, 
                    'error': f'Error al procesar con Grok ({modelo_usado}): {str(e)}',
                    'trace': traceback.format_exc()
                }), 500
        
        # Guardar respuesta en archivo de texto
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        output_file = os.path.join(app.config['OUTPUT_FOLDER'], f'resultado_{timestamp}.txt')
        
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(response_text)
        
        print(f"\nResultado guardado: {os.path.basename(output_file)}")
        
        # Generar SALIDA 1: Data en Bruto (95 campos en una sola hoja)
        excel_file_bruto = None
        # Generar SALIDA 2: Tablas Normalizadas (múltiples pestañas)
        excel_file_normalizado = None
        
        try:
            lines = response_text.split('\n')
            table_lines = [line for line in lines if '|' in line]
            
            if table_lines:
                rows = []
                headers = None
                for line in table_lines:
                    if '---' in line:
                        continue
                    cells = [cell.strip() for cell in line.split('|')[1:-1]]
                    if headers is None:
                        headers = cells
                    else:
                        rows.append(cells)
                
                if headers and rows:
                    df = pd.DataFrame(rows, columns=headers)
                    
                    # SALIDA 1: Data en Bruto (una sola pestaña con todos los campos)
                    excel_file_bruto = os.path.join(app.config['OUTPUT_FOLDER'], f'SALIDA1_DataBruto_{timestamp}.xlsx')
                    df.to_excel(excel_file_bruto, index=False, sheet_name='Data Completa', engine='openpyxl')
                    print(f"✓ SALIDA 1 creada: {os.path.basename(excel_file_bruto)}")
                    
                    # SALIDA 2: Tablas Normalizadas (múltiples pestañas)
                    excel_file_normalizado = os.path.join(app.config['OUTPUT_FOLDER'], f'SALIDA2_Normalizado_{timestamp}.xlsx')
                    
                    with pd.ExcelWriter(excel_file_normalizado, engine='openpyxl') as writer:
                        # Pestaña 1: PERSONAS (extraer campos de persona)
                        campos_persona = ['CODIGO_UNICO', 'CI_TITULAR', 'RUC', 'NOMBRE', 'TELEFONO', 
                                        'CORREO', 'CIUDAD', 'NOMBRE_EMPRESA', 'NOMBRE_REP_LEGAL']
                        df_personas = df[[c for c in campos_persona if c in df.columns]].copy()
                        df_personas.to_excel(writer, sheet_name='PERSONAS', index=False)
                        
                        # Pestaña 2: CLIENTE
                        campos_cliente = ['CODIGO_UNICO', 'CODIGO_BISS_CLIENTE', 'CLIENTE_DESDE', 
                                        'CUPO', 'CANTIDAD_COMPRAS', 'TOTAL_COMPRAS', 'SCORE_TITULAR']
                        df_cliente = df[[c for c in campos_cliente if c in df.columns]].copy()
                        df_cliente.to_excel(writer, sheet_name='CLIENTE', index=False)
                        
                        # Pestaña 3: VENDEDOR
                        campos_vendedor = ['VENDEDOR', 'CODIGO_BISS_VENDEDOR']
                        df_vendedor = df[[c for c in campos_vendedor if c in df.columns]].copy()
                        df_vendedor.drop_duplicates().to_excel(writer, sheet_name='VENDEDOR', index=False)
                        
                        # Pestaña 4: SOLICITUD_CREDITO
                        campos_solicitud = ['CODIGO_UNICO', 'NUMERO_FOLDER', 'FECHA_INFORME', 'CUPO',
                                          'RIESGO_TOTAL', 'ESTADO_INFORME', 'APROBADO_POR', 'FECHA_DECISION']
                        df_solicitud = df[[c for c in campos_solicitud if c in df.columns]].copy()
                        df_solicitud.to_excel(writer, sheet_name='SOLICITUD_CREDITO', index=False)
                        
                        # Pestaña 5: GARANTE
                        campos_garante = ['CODIGO_UNICO', 'CI_GARANTE', 'NOMBRE_GARANTE', 'SCORE_GARANTE',
                                        'CI_CONYUGUE', 'NOMBRE_CONYUGUE', 'SCORE_CONYUGUE']
                        df_garante = df[[c for c in campos_garante if c in df.columns]].copy()
                        df_garante.to_excel(writer, sheet_name='GARANTE', index=False)
                        
                        # Pestaña 6: REFERENCIAS
                        campos_referencias = ['CODIGO_UNICO', 'BANCO', 'TIPO_CUENTA', 'CUENTA',
                                            'FECHA_APERTURA_CUENTA', 'CHEQUE_PROTESTADO', 'PROVEEDORES']
                        df_referencias = df[[c for c in campos_referencias if c in df.columns]].copy()
                        df_referencias.to_excel(writer, sheet_name='REFERENCIAS', index=False)
                        
                        # Pestaña 7: DOCUMENTOS
                        campos_documentos = ['CODIGO_UNICO', 'FUNCION_JUDICIAL_TITULAR', 'FECHA_FJ_TITULAR',
                                           'IESS', 'SRI', 'IMPUESTO_PREDIAL', 'SUPER_COMPANIAS', 'MATRICULA_VEHICULO']
                        df_documentos = df[[c for c in campos_documentos if c in df.columns]].copy()
                        df_documentos.to_excel(writer, sheet_name='DOCUMENTOS', index=False)
                        
                        # Pestaña 8: FOLDER_MAESTRO
                        campos_folder = ['NUMERO_FOLDER', 'CODIGO_UNICO', 'CARPETA_COMPLETA', 'ARCHIVO_ORIGEN']
                        df_folder = df[[c for c in campos_folder if c in df.columns]].copy()
                        df_folder.to_excel(writer, sheet_name='FOLDER_MAESTRO', index=False)
                        
                        # Pestaña 9: TRANSACCIONES
                        campos_transacciones = ['CODIGO_UNICO', 'COTIZACION', 'FECHA_COTIZACION', 'TOTAL_COTIZACION',
                                              'TOTAL_ESTADO_CUENTA', 'POR_VENCER', 'VENCIDA']
                        df_transacciones = df[[c for c in campos_transacciones if c in df.columns]].copy()
                        df_transacciones.to_excel(writer, sheet_name='TRANSACCIONES', index=False)
                    
                    print(f"✓ SALIDA 2 creada: {os.path.basename(excel_file_normalizado)} (9 pestañas)")
                    
        except Exception as e:
            print(f"Error creando Excel: {str(e)}")
        
        return jsonify({
            'success': True,
            'message': f'{len(archivos_excel)} archivos procesados - 2 SALIDAS Excel generadas',
            'archivos_procesados': len(archivos_excel),
            'modelo_usado': modelo_usado,
            'modelos_disponibles': modelos_disponibles,
            'resultado': response_text[:500] + '...' if len(response_text) > 500 else response_text,
            'archivo_salida': os.path.basename(output_file),
            'archivo_excel_bruto': os.path.basename(excel_file_bruto) if excel_file_bruto else None,
            'archivo_excel_normalizado': os.path.basename(excel_file_normalizado) if excel_file_normalizado else None
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e), 'trace': traceback.format_exc()}), 500


@app.route('/api/listar-archivos', methods=['GET'])
def listar_archivos():
    """Listar archivos de salida generados"""
    try:
        archivos = []
        for file in os.listdir(app.config['OUTPUT_FOLDER']):
            file_path = os.path.join(app.config['OUTPUT_FOLDER'], file)
            archivos.append({
                'nombre': file,
                'tamano': os.path.getsize(file_path),
                'fecha': datetime.fromtimestamp(os.path.getmtime(file_path)).isoformat()
            })
        
        return jsonify({'success': True, 'archivos': archivos})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/descargar/<filename>')
def descargar_archivo(filename):
    """Descargar archivo de salida"""
    try:
        file_path = os.path.join(app.config['OUTPUT_FOLDER'], filename)
        return send_file(file_path, as_attachment=True)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 404


@app.route('/api/unificar-todos', methods=['POST'])
def unificar_todos():
    """Unificar todos los archivos Excel en uno solo"""
    try:
        archivos_excel = [f for f in os.listdir(app.config['OUTPUT_FOLDER']) if f.endswith('.xlsx')]
        
        if not archivos_excel:
            return jsonify({'success': False, 'error': 'No hay archivos Excel para unificar'}), 400
        
        dfs = []
        for file in archivos_excel:
            file_path = os.path.join(app.config['OUTPUT_FOLDER'], file)
            df = pd.read_excel(file_path)
            dfs.append(df)
        
        df_unificado = pd.concat(dfs, ignore_index=True)
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        output_file = os.path.join(app.config['OUTPUT_FOLDER'], f'UNIFICADO_{timestamp}.xlsx')
        df_unificado.to_excel(output_file, index=False, engine='openpyxl')
        
        return jsonify({
            'success': True,
            'message': f'{len(archivos_excel)} archivos unificados',
            'archivo': os.path.basename(output_file),
            'total_registros': len(df_unificado)
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


# ============================================================================
# PUNTO DE ENTRADA
# ============================================================================

if __name__ == '__main__':
    print("="*80)
    print("Sistema de Extracción Automatizada de Datos con Grok")
    print("EMPROSERVIS - v3.0 (GROK 4.1 FAST - GRATUITO)")
    print("="*80)
    print(f"Modelo AI: {DEFAULT_MODEL}")
    print(f"Ventana contexto: 2M tokens")
    print(f"Costo: GRATIS")
    print(f"Procesamiento: Excel Directo (sin PDF)")
    print(f"Servidor: http://{HOST}:{PORT}")
    print("="*80)
    app.run(debug=DEBUG, host=HOST, port=PORT)
