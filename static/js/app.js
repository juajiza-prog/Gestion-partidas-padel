// Estado global
let usuarioActual = null;
let nombreUsuario = null;
let conversationHistory = [];

// Inicializar aplicación
document.addEventListener('DOMContentLoaded', function() {
    cargarUsuarios();
    cargarLugares();
});

// ========== GESTIÓN DE USUARIOS ==========

async function cargarUsuarios() {
    try {
        const response = await fetch('/api/usuarios');
        const data = await response.json();
        
        const select = document.getElementById('usuarioSelect');
        select.innerHTML = '<option value="">Selecciona tu teléfono</option>';
        
        data.usuarios.forEach(usuario => {
            const option = document.createElement('option');
            option.value = JSON.stringify({telefono: usuario.telefono, nombre: usuario.nombre});
            const displayNombre = usuario.nombre || 'Sin nombre';
            option.textContent = `${usuario.telefono} (${displayNombre})`;
            select.appendChild(option);
        });
    } catch (error) {
        console.error('Error al cargar usuarios:', error);
        mostrarAlerta('Error al cargar usuarios', 'error');
    }
}

async function buscarUsuario() {
    const digitos = document.getElementById('digitosInput').value;
    
    if (digitos.length !== 4) {
        mostrarAlerta('Debes introducir exactamente 4 dígitos', 'error');
        return;
    }

    try {
        const response = await fetch('/api/usuarios/buscar', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({ultimos_digitos: digitos})
        });

        if (response.ok) {
            const data = await response.json();
            if (data.usuarios.length === 1) {
                identificarUsuario(data.usuarios[0].telefono, data.usuarios[0].nombre);
            } else if (data.usuarios.length > 1) {
                mostrarAlerta('Se encontraron múltiples usuarios. Selecciona uno de la lista.', 'info');
            }
        } else {
            mostrarAlerta('Usuario no encontrado', 'error');
        }
    } catch (error) {
        console.error('Error al buscar usuario:', error);
        mostrarAlerta('Error al buscar usuario', 'error');
    }
}

function seleccionarUsuario() {
    const select = document.getElementById('usuarioSelect');
    const value = select.value;
    
    if (value) {
        const userData = JSON.parse(value);
        identificarUsuario(userData.telefono, userData.nombre);
    }
}

function identificarUsuario(telefono, nombre) {
    usuarioActual = telefono;
    nombreUsuario = nombre;
    
    // Si no tiene nombre, mostrar modal
    if (!nombre) {
        mostrarModalNombre(telefono);
        return;
    }
    
    // Continuar con identificación normal
    completarIdentificacion();
}

function mostrarModalNombre(telefono) {
    document.getElementById('modalNombre').style.display = 'flex';
    document.getElementById('inputNombre').focus();
}

async function guardarNombre(event) {
    event.preventDefault();
    
    const nombre = document.getElementById('inputNombre').value.trim();
    
    if (!nombre) {
        mostrarAlerta('Por favor, introduce tu nombre', 'error');
        return;
    }
    
    try {
        const response = await fetch('/api/usuarios/guardar-nombre', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({
                telefono: usuarioActual,
                nombre: nombre
            })
        });
        
        if (response.ok) {
            nombreUsuario = nombre;
            document.getElementById('modalNombre').style.display = 'none';
            document.getElementById('inputNombre').value = '';
            completarIdentificacion();
            mostrarAlerta(`¡Bienvenido ${nombre}!`, 'success');
        } else {
            mostrarAlerta('Error al guardar el nombre', 'error');
        }
    } catch (error) {
        console.error('Error al guardar nombre:', error);
        mostrarAlerta('Error al guardar el nombre', 'error');
    }
}

function completarIdentificacion() {
    // Mostrar info del usuario
    document.getElementById('nombreUsuario').textContent = nombreUsuario || usuarioActual;
    document.getElementById('telefonoUsuario').textContent = usuarioActual;
    document.getElementById('usuarioInfo').style.display = 'block';
    
    // Ocultar opciones de auth
    document.querySelector('.auth-options').style.display = 'none';
    
    // Mostrar app principal y chatbot
    document.getElementById('mainApp').style.display = 'block';
    document.getElementById('chatbotFixed').style.display = 'block';
    
    // Cargar partidas futuras por defecto
    cargarPartidas(true);
    
    mostrarAlerta(`¡Bienvenido ${nombreUsuario || usuarioActual}!`, 'success');
}

function cerrarSesion() {
    usuarioActual = null;
    nombreUsuario = null;
    conversationHistory = [];
    
    // Resetear UI
    document.getElementById('usuarioInfo').style.display = 'none';
    document.querySelector('.auth-options').style.display = 'grid';
    document.getElementById('mainApp').style.display = 'none';
    document.getElementById('chatbotFixed').style.display = 'none';
    document.getElementById('digitosInput').value = '';
    document.getElementById('usuarioSelect').value = '';
}

// ========== GESTIÓN DE TABS ==========

function cambiarTab(tabName) {
    // Desactivar todos los tabs
    document.querySelectorAll('.tab').forEach(tab => {
        tab.classList.remove('active');
    });
    document.querySelectorAll('.tab-content').forEach(content => {
        content.classList.remove('active');
    });
    
    // Activar tab seleccionado
    event.target.classList.add('active');
    document.getElementById('tab' + tabName.charAt(0).toUpperCase() + tabName.slice(1)).classList.add('active');
    
    // Cargar datos según el tab
    if (tabName === 'partidas') {
        cargarPartidas(true);
    }
}

// ========== GESTIÓN DE LUGARES ==========

async function cargarLugares() {
    try {
        const response = await fetch('/api/lugares');
        const data = await response.json();
        
        const select = document.getElementById('lugarSelect');
        select.innerHTML = '<option value="">Selecciona un lugar</option>';
        
        data.lugares.forEach(lugar => {
            const option = document.createElement('option');
            option.value = lugar.nombre;
            option.textContent = lugar.nombre;
            select.appendChild(option);
        });
    } catch (error) {
        console.error('Error al cargar lugares:', error);
    }
}

// ========== GESTIÓN DE PARTIDAS ==========

async function cargarPartidas(futuras = true) {
    const container = document.getElementById('partidasContainer');
    container.innerHTML = '<p class="loading">Cargando partidas...</p>';
    
    try {
        const response = await fetch(`/api/partidas?futuras=${futuras}`);
        const data = await response.json();
        
        if (data.partidas.length === 0) {
            container.innerHTML = `<p class="loading">No hay partidas ${futuras ? 'futuras' : 'pasadas'}</p>`;
            return;
        }
        
        container.innerHTML = '';
        
        data.partidas.forEach(partida => {
            const card = crearPartidaCard(partida, futuras);
            container.appendChild(card);
        });
    } catch (error) {
        console.error('Error al cargar partidas:', error);
        container.innerHTML = '<p class="loading">Error al cargar partidas</p>';
    }
}

function crearPartidaCard(partida, esFutura) {
    const card = document.createElement('div');
    card.className = 'partida-card';
    
    const fecha = new Date(partida.fecha + 'T00:00:00');
    const fechaFormateada = fecha.toLocaleDateString('es-ES', {
        weekday: 'long',
        year: 'numeric',
        month: 'long',
        day: 'numeric'
    });
    
    // Jugadores
    const jugadoresHTML = partida.jugadores.map(j => 
        `<span class="jugador-badge">${j.slice(-4)}</span>`
    ).join('');
    
    const plazasLibresHTML = Array(partida.plazas_libres).fill(0).map(() => 
        '<span class="plaza-libre">Plaza libre</span>'
    ).join('');
    
    // Determinar si el usuario actual puede apuntarse
    const puedeApuntarse = esFutura && 
                          partida.plazas_libres > 0 && 
                          !partida.jugadores.includes(usuarioActual);
    
    const esCreador = partida.creador === usuarioActual;
    
    card.innerHTML = `
        <div class="partida-header">
            <div class="partida-lugar">${partida.lugar}</div>
            <div class="partida-fecha">${fechaFormateada} - ${partida.hora}</div>
        </div>
        <div class="partida-info">
            <p><strong>ID:</strong> ${partida.id}</p>
            <p><strong>Jugadores:</strong> ${partida.jugadores.length}/4</p>
            <div class="jugadores-list">
                ${jugadoresHTML}
                ${plazasLibresHTML}
            </div>
            ${partida.completa ? '<div class="partida-completa">✅ PARTIDA COMPLETA</div>' : ''}
        </div>
        <div class="partida-actions">
            ${puedeApuntarse ? `<button onclick="apuntarsePartida(${partida.id})" class="btn btn-success">Apuntarme</button>` : ''}
            ${esCreador && esFutura ? `<button onclick="eliminarPartida(${partida.id})" class="btn btn-danger">Eliminar</button>` : ''}
        </div>
    `;
    
    return card;
}

async function crearPartida(event) {
    event.preventDefault();
    
    const lugar = document.getElementById('lugarSelect').value;
    const fecha = document.getElementById('fechaInput').value;
    const hora = document.getElementById('horaInput').value;
    
    try {
        const response = await fetch('/api/partidas', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({
                lugar: lugar,
                fecha: fecha,
                hora: hora,
                telefono_creador: usuarioActual
            })
        });
        
        if (response.ok) {
            const data = await response.json();
            mostrarAlerta('¡Partida creada exitosamente!', 'success');
            
            // Resetear formulario
            document.getElementById('crearPartidaForm').reset();
            
            // Cambiar a tab de partidas
            cambiarTab('partidas');
            cargarPartidas(true);
        } else {
            const error = await response.json();
            mostrarAlerta(error.detail || 'Error al crear partida', 'error');
        }
    } catch (error) {
        console.error('Error al crear partida:', error);
        mostrarAlerta('Error al crear partida', 'error');
    }
}

async function apuntarsePartida(partidaId) {
    try {
        const response = await fetch('/api/partidas/apuntar', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({
                partida_id: partidaId,
                telefono: usuarioActual
            })
        });
        
        if (response.ok) {
            mostrarAlerta('¡Te has apuntado correctamente!', 'success');
            cargarPartidas(true);
        } else {
            const error = await response.json();
            mostrarAlerta(error.detail || 'Error al apuntarse', 'error');
        }
    } catch (error) {
        console.error('Error al apuntarse:', error);
        mostrarAlerta('Error al apuntarse a la partida', 'error');
    }
}

async function eliminarPartida(partidaId) {
    if (!confirm('¿Estás seguro de que quieres eliminar esta partida?')) {
        return;
    }
    
    try {
        const response = await fetch(`/api/partidas/${partidaId}?telefono=${usuarioActual}`, {
            method: 'DELETE'
        });
        
        if (response.ok) {
            mostrarAlerta('Partida eliminada correctamente', 'success');
            cargarPartidas(true);
        } else {
            const error = await response.json();
            mostrarAlerta(error.detail || 'Error al eliminar partida', 'error');
        }
    } catch (error) {
        console.error('Error al eliminar partida:', error);
        mostrarAlerta('Error al eliminar partida', 'error');
    }
}

// ========== CHATBOT ==========

function toggleChatbot() {
    const content = document.getElementById('chatbotContent');
    const btn = event.target;
    
    if (content.style.display === 'none') {
        content.style.display = 'flex';
        btn.textContent = '−';
    } else {
        content.style.display = 'none';
        btn.textContent = '+';
    }
}

async function enviarMensaje(event) {
    event.preventDefault();
    
    const input = document.getElementById('chatInput');
    const mensaje = input.value.trim();
    
    if (!mensaje) return;
    
    // Añadir mensaje del usuario
    agregarMensaje(mensaje, 'user');
    input.value = '';
    
    // Mostrar indicador de escritura
    const chatMessages = document.getElementById('chatMessages');
    const typingIndicator = document.createElement('div');
    typingIndicator.className = 'message bot-message';
    typingIndicator.innerHTML = '<p>Escribiendo...</p>';
    typingIndicator.id = 'typing';
    chatMessages.appendChild(typingIndicator);
    chatMessages.scrollTop = chatMessages.scrollHeight;
    
    try {
        const response = await fetch('/api/chat', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({
                message: mensaje,
                conversation_history: conversationHistory
            })
        });
        
        // Eliminar indicador de escritura
        document.getElementById('typing')?.remove();
        
        if (response.ok) {
            const data = await response.json();
            agregarMensaje(data.response, 'bot');
            
            // Actualizar historial
            conversationHistory.push({role: 'user', content: mensaje});
            conversationHistory.push({role: 'assistant', content: data.response});
            
            // Limitar historial a últimos 10 mensajes
            if (conversationHistory.length > 20) {
                conversationHistory = conversationHistory.slice(-20);
            }
        } else {
            agregarMensaje('Lo siento, ha ocurrido un error.', 'bot');
        }
    } catch (error) {
        console.error('Error en chat:', error);
        document.getElementById('typing')?.remove();
        agregarMensaje('Error al conectar con el asistente.', 'bot');
    }
}

function agregarMensaje(texto, tipo) {
    const chatMessages = document.getElementById('chatMessages');
    const mensaje = document.createElement('div');
    mensaje.className = `message ${tipo}-message`;
    
    const nombre = tipo === 'user' ? 'Tú' : 'Asistente';
    mensaje.innerHTML = `<strong>${nombre}:</strong><p>${texto}</p>`;
    
    chatMessages.appendChild(mensaje);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

// ========== UTILIDADES ==========

function mostrarAlerta(mensaje, tipo) {
    // Crear alerta
    const alerta = document.createElement('div');
    alerta.className = `alert alert-${tipo}`;
    alerta.textContent = mensaje;
    
    // Insertar al inicio del container
    const container = document.querySelector('.container');
    const header = document.querySelector('.header');
    container.insertBefore(alerta, header.nextSibling);
    
    // Auto-eliminar después de 5 segundos
    setTimeout(() => {
        alerta.remove();
    }, 5000);
}
