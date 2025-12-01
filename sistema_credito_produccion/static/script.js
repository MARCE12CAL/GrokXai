// ============================================================================
// FUNCIONES DE MENSAJES
// ============================================================================

function mostrarMensaje(elementId, mensaje, tipo) {
    const elemento = document.getElementById(elementId);
    elemento.textContent = mensaje;
    elemento.className = `message ${tipo}`;
    elemento.style.display = 'block';
    
    // Auto-ocultar después de 10 segundos si es éxito
    if (tipo === 'success') {
        setTimeout(() => {
            elemento.style.display = 'none';
        }, 10000);
    }
}

function limpiarMensaje(elementId) {
    const elemento = document.getElementById(elementId);
    elemento.style.display = 'none';
}

// ============================================================================
// CONFIGURACIÓN
// ============================================================================

async function crearCSV() {
    const carpetasText = document.getElementById('carpetas').value;
    const carpetas = carpetasText.split('\n').filter(c => c.trim() !== '');
    
    if (carpetas.length === 0) {
        mostrarMensaje('msg1', 'Por favor ingresa al menos una carpeta', 'error');
        return;
    }
    
    try {
        const response = await fetch('/api/crear-config', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ carpetas })
        });
        
        const data = await response.json();
        
        if (data.success) {
            mostrarMensaje('msg1', `${data.message} (${data.archivos} archivos)`, 'success');
        } else {
            mostrarMensaje('msg1', `Error: ${data.error}`, 'error');
        }
    } catch (error) {
        mostrarMensaje('msg1', `Error de conexión: ${error.message}`, 'error');
    }
}

// ============================================================================
// PROCESAMIENTO
// ============================================================================

async function procesar() {
    const btnProcesar = document.getElementById('btnProcesar');
    const progressContainer = document.getElementById('progressContainer');
    const progressBar = document.getElementById('progressBar');
    const statusMsg = document.getElementById('statusMsg');
    
    // Deshabilitar botón
    btnProcesar.disabled = true;
    btnProcesar.textContent = 'Procesando...';
    
    // Mostrar barra de progreso
    progressContainer.style.display = 'block';
    progressBar.style.width = '10%';
    progressBar.textContent = '10%';
    statusMsg.textContent = 'Convirtiendo archivos Excel a PDF...';
    
    try {
        // Simular progreso mientras se procesa
        let progreso = 10;
        const intervalo = setInterval(() => {
            if (progreso < 90) {
                progreso += 5;
                progressBar.style.width = `${progreso}%`;
                progressBar.textContent = `${progreso}%`;
                
                if (progreso === 30) {
                    statusMsg.textContent = 'Extrayendo texto de archivos Excel...';
                } else if (progreso === 50) {
                    statusMsg.textContent = 'Enviando a Grok AI (x.AI)...';
                } else if (progreso === 70) {
                    statusMsg.textContent = 'Procesando con Grok Beta...';
                } else if (progreso === 85) {
                    statusMsg.textContent = 'Generando archivos de salida...';
                }
            }
        }, 1000);
        
        const response = await fetch('/api/procesar', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            }
        });
        
        clearInterval(intervalo);
        
        const data = await response.json();
        
        if (data.success) {
            progressBar.style.width = '100%';
            progressBar.textContent = '100%';
            statusMsg.textContent = 'Completado - 2 Excel generados';
            
            let mensaje = `${data.message}\n`;
            mensaje += `Modelo: ${data.modelo_usado}\n`;
            mensaje += `\nARCHIVOS GENERADOS:\n`;
            mensaje += `- TXT: ${data.archivo_salida}\n`;
            if (data.archivo_excel_bruto) {
                mensaje += `- SALIDA 1 (Data Bruto): ${data.archivo_excel_bruto}\n`;
            }
            if (data.archivo_excel_normalizado) {
                mensaje += `- SALIDA 2 (Normalizado): ${data.archivo_excel_normalizado}`;
            }
            
            mostrarMensaje('msg2', mensaje, 'success');
            
            // Auto-listar archivos
            setTimeout(() => {
                listarArchivos();
            }, 1000);
        } else {
            progressBar.style.width = '0%';
            statusMsg.textContent = 'Error en el procesamiento';
            mostrarMensaje('msg2', `Error: ${data.error}`, 'error');
        }
    } catch (error) {
        progressBar.style.width = '0%';
        statusMsg.textContent = 'Error de conexión';
        mostrarMensaje('msg2', `Error de conexión: ${error.message}`, 'error');
    } finally {
        // Rehabilitar botón
        btnProcesar.disabled = false;
        btnProcesar.textContent = 'Iniciar Procesamiento';
        
        // Ocultar barra de progreso después de 5 segundos
        setTimeout(() => {
            progressContainer.style.display = 'none';
        }, 5000);
    }
}

// ============================================================================
// GESTIÓN DE ARCHIVOS
// ============================================================================

async function listarArchivos() {
    try {
        const response = await fetch('/api/listar-archivos');
        const data = await response.json();
        
        if (data.success) {
            const lista = document.getElementById('archivosLista');
            
            if (data.archivos.length === 0) {
                lista.innerHTML = '<p style="text-align: center; color: #666; padding: 20px;">No hay archivos procesados aún</p>';
                return;
            }
            
            lista.innerHTML = '';
            
            data.archivos.forEach(archivo => {
                const item = document.createElement('div');
                item.className = 'archivo-item';
                
                const tamanoKB = (archivo.tamano / 1024).toFixed(2);
                const fecha = new Date(archivo.fecha).toLocaleString('es-ES');
                
                item.innerHTML = `
                    <div class="archivo-info">
                        <div class="archivo-nombre">${archivo.nombre}</div>
                        <div class="archivo-detalles">Tamaño: ${tamanoKB} KB | Fecha: ${fecha}</div>
                    </div>
                    <div class="archivo-acciones">
                        <button onclick="descargarArchivo('${archivo.nombre}')">Descargar</button>
                    </div>
                `;
                
                lista.appendChild(item);
            });
            
            mostrarMensaje('msg3', `${data.archivos.length} archivos encontrados`, 'info');
        } else {
            mostrarMensaje('msg3', `Error: ${data.error}`, 'error');
        }
    } catch (error) {
        mostrarMensaje('msg3', `Error de conexión: ${error.message}`, 'error');
    }
}

function descargarArchivo(filename) {
    window.location.href = `/api/descargar/${filename}`;
}

async function unificarTodos() {
    if (!confirm('¿Unificar todos los archivos Excel en uno solo?')) {
        return;
    }
    
    try {
        const response = await fetch('/api/unificar-todos', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            }
        });
        
        const data = await response.json();
        
        if (data.success) {
            mostrarMensaje('msg3', `${data.message} - Total de registros: ${data.total_registros}`, 'success');
            listarArchivos();
        } else {
            mostrarMensaje('msg3', `Error: ${data.error}`, 'error');
        }
    } catch (error) {
        mostrarMensaje('msg3', `Error de conexión: ${error.message}`, 'error');
    }
}

// ============================================================================
// EDITOR DE PROMPT
// ============================================================================

async function abrirEditorPrompt() {
    const modal = document.getElementById('modalPrompt');
    const editor = document.getElementById('promptEditor');
    
    try {
        const response = await fetch('/api/prompt');
        const data = await response.json();
        editor.value = data.prompt;
        modal.style.display = 'block';
    } catch (error) {
        alert('Error al cargar el prompt: ' + error.message);
    }
}

function cerrarEditorPrompt() {
    const modal = document.getElementById('modalPrompt');
    modal.style.display = 'none';
}

async function guardarPrompt() {
    const editor = document.getElementById('promptEditor');
    const prompt = editor.value;
    
    if (!prompt.trim()) {
        alert('El prompt no puede estar vacío');
        return;
    }
    
    try {
        const response = await fetch('/api/prompt', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ prompt })
        });
        
        const data = await response.json();
        
        if (data.success) {
            alert('Prompt guardado correctamente');
            cerrarEditorPrompt();
        } else {
            alert('Error al guardar: ' + data.error);
        }
    } catch (error) {
        alert('Error de conexión: ' + error.message);
    }
}

async function restaurarPromptDefault() {
    if (!confirm('¿Restaurar el prompt a la configuración predeterminada?')) {
        return;
    }
    
    const promptDefault = `Eres un asistente experto en extracción de datos de formularios de solicitud de crédito.

A continuación recibirás el contenido extraído de varios archivos Excel que contienen solicitudes de crédito.

Tu tarea es:
1. Extraer TODOS los datos relevantes de cada solicitud
2. Identificar campos como: nombres, cédulas, teléfonos, direcciones, referencias, montos, plazos, garantías, etc.
3. Organizar la información en una tabla markdown clara y estructurada
4. Incluir TODOS los campos disponibles, incluso si algunos están vacíos
5. Asignar un ID único a cada solicitud

FORMATO DE SALIDA (tabla markdown):

| ID | Nombres | Apellidos | Cédula | Teléfono | Email | Dirección | Monto_Solicitado | Plazo_Meses | Tipo_Garantía | Nombre_Garante | Cédula_Garante | Teléfono_Garante | Relación_Garante | Estado_Civil | Ocupación | Ingresos_Mensuales | Egresos_Mensuales | Referencias_Personales | Observaciones |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|

IMPORTANTE:
- Si un campo no existe, coloca "N/A"
- Si hay múltiples valores separados, usa punto y coma (;)
- Mantén los formatos numéricos sin símbolos especiales
- Extrae TODA la información disponible
- Sé preciso y completo

Procesa ahora los siguientes archivos:`;
    
    document.getElementById('promptEditor').value = promptDefault;
}

// Cerrar modal al hacer clic fuera de él
window.onclick = function(event) {
    const modal = document.getElementById('modalPrompt');
    if (event.target === modal) {
        cerrarEditorPrompt();
    }
}
