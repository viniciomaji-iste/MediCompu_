import sqlite3
import hashlib
import re
import os
import getpass 

# --- Configuración del Sistema ---
DB_FILE = 'medicompu_db.db'
DEFAULT_ADMIN_PASSWORD = "AdminSeguro#2025" 

# --- Funciones de Seguridad ---

def hash_password(password, salt=None):
    """Genera el hash SHA-256 de una contraseña, incluyendo un salt."""
    if salt is None:
        salt = os.urandom(16).hex()
    hashed_pw = hashlib.sha256((salt + password).encode('utf-8')).hexdigest()
    return f"{salt}${hashed_pw}"

def check_password(stored_password, provided_password):
    """Verifica si una contraseña coincide con el hash almacenado."""
    try:
        salt, stored_hash = stored_password.split('$')
        provided_hash = hashlib.sha256((salt + provided_password).encode('utf-8')).hexdigest()
        return stored_hash == provided_hash
    except ValueError:
        return False

def is_password_secure(password):
    """Verifica que la contraseña cumpla con criterios de seguridad: >8, mayús, minús, números, símbolo."""
    if len(password) < 8: return False
    if not re.search(r"[A-Z]", password): return False
    if not re.search(r"[a-z]", password): return False
    if not re.search(r"[0-9]", password): return False
    if not re.search(r"[!@#$%^&*()_+=\-{}[\]|:;\"'<,>.?/]", password): return False 
    return True

# --- Base de Datos (Conexión y Setup) ---

def get_db_connection():
    """Establece la conexión a la base de datos."""
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row 
    return conn

def init_db():
    """Inicialización de tablas y datos semilla."""
    conn = get_db_connection()
    cursor = conn.cursor()

    # Creación de Tablas
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS equipos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fecha_ingreso TEXT NOT NULL, marca TEXT NOT NULL, modelo TEXT NOT NULL, 
            serie TEXT NOT NULL UNIQUE, tipo_equipo TEXT NOT NULL, danho TEXT NOT NULL,
            necesidad_cliente TEXT, valor_estimado REAL, tecnico_asignado TEXT,
            estado TEXT NOT NULL, fecha_entrega_estimada TEXT, es_emergencia INTEGER
        )
    """)

    # 3. Datos de Usuarios Iniciales
    try:
        if not cursor.execute("SELECT username FROM users WHERE username = 'admin'").fetchone():
            print(f"Creando usuario 'admin' por defecto. Contraseña inicial: {DEFAULT_ADMIN_PASSWORD}")
            hashed_admin_pw = hash_password(DEFAULT_ADMIN_PASSWORD) 
            cursor.execute("INSERT INTO users (username, password_hash) VALUES (?, ?)", 
                           ('admin', hashed_admin_pw))
    except sqlite3.IntegrityError:
        pass 

    # 4. Datos de Mantenimiento Semilla (30+ registros)
    if cursor.execute("SELECT COUNT(*) FROM equipos").fetchone()[0] < 30:
        print("Insertando 30 registros de ejemplo...")
        seed_data = [
            ('2025-10-01', 'HP', 'ProBook G8', 'LPT001', 'Laptop', 'Pantalla rota', 'Reemplazo', 350.00, 'Marco', 'Listo', '2025-10-05', 0),
            ('2025-10-02', 'Dell', 'Latitude 5420', 'LPT002', 'Laptop', 'Lento, virus', 'Formateo', 80.00, 'Marco', 'Entregado', '2025-10-03', 1),
            ('2025-10-05', 'Lenovo', 'IdeaPad 3', 'LPT003', 'Laptop', 'No enciende', 'Revisar placa', 150.00, 'Maji', 'En Proceso', '2025-10-10', 0),
            ('2025-10-08', 'Acer', 'Nitro 5', 'LPT004', 'Laptop', 'Teclado dañado', 'Cambio', 55.00, 'Marco', 'Listo', '2025-10-09', 1),
            ('2025-10-10', 'Asus', 'ROG Zephyrus', 'LPT005', 'Laptop', 'Mantenimiento preventivo', 'Limpieza', 40.00, 'Maji', 'Entregado', '2025-10-10', 0),
            ('2025-10-15', 'HP', 'Spectre x360', 'LPT006', 'Laptop', 'Batería inflada', 'Reemplazo', 120.00, 'Marco', 'Pendiente', '2025-10-20', 0),
            ('2025-10-18', 'Apple', 'MacBook Air M1', 'LPT007', 'Laptop', 'Problemas con cargador', 'Revisión puerto', 60.00, 'Maji', 'En Proceso', '2025-10-22', 0),
            ('2025-10-22', 'Dell', 'XPS 13', 'LPT008', 'Laptop', 'Actualización de SSD', 'Instalar 1TB SSD', 180.00, 'Marco', 'Listo', '2025-10-25', 0),
            ('2025-10-25', 'Lenovo', 'ThinkPad P1', 'LPT009', 'Laptop', 'Sobrecalentamiento', 'Cambio pasta térmica', 35.00, 'Maji', 'Entregado', '2025-10-26', 1),
            ('2025-10-28', 'HP', 'EliteBook', 'LPT010', 'Laptop', 'Falla de RAM', 'Reemplazo de módulo', 95.00, 'Marco', 'Pendiente', '2025-11-03', 0),
            ('2025-10-01', 'Epson', 'EcoTank L3150', 'PRN001', 'Impresora', 'No imprime negro', 'Limpieza de cabezales', 44.99, 'Maji', 'En Proceso', '2025-10-04', 0),
            ('2025-10-03', 'Canon', 'Pixma MG3600', 'PRN002', 'Impresora', 'Error de cartucho', 'Limpieza de contactos', 25.00, 'Marco', 'Listo', '2025-10-05', 0),
            ('2025-10-06', 'HP', 'LaserJet M15w', 'PRN003', 'Impresora', 'Atasco constante', 'Ajuste de rodillos', 50.00, 'Maji', 'Pendiente', '2025-10-11', 0),
            ('2025-10-09', 'Brother', 'MFC-J497DW', 'PRN004', 'Impresora', 'Bandeja rota', 'Reemplazo de pieza', 65.00, 'Marco', 'Entregado', '2025-10-10', 0),
            ('2025-10-12', 'Samsung', 'Xpress M2020', 'PRN005', 'Impresora', 'Ruido fuerte', 'Revisión motor', 70.00, 'Maji', 'En Proceso', '2025-10-16', 1),
            ('2025-10-16', 'Xerox', 'Phaser 3020', 'PRN006', 'Impresora', 'Mala calidad de impresión', 'Cambio de tóner y limpieza', 40.00, 'Marco', 'Listo', '2025-10-18', 0),
            ('2025-10-19', 'Epson', 'WF-2860', 'PRN007', 'Impresora', 'Falla de red Wi-Fi', 'Configuración de red', 30.00, 'Maji', 'Entregado', '2025-10-19', 0),
            ('2025-10-23', 'Canon', 'G3000', 'PRN008', 'Impresora', 'Fuga de tinta', 'Sello de depósito', 85.00, 'Marco', 'Pendiente', '2025-10-30', 0),
            ('2025-10-26', 'HP', 'Smart Tank', 'PRN009', 'Impresora', 'No jala el papel', 'Ajuste de pick-up roller', 45.00, 'Maji', 'En Proceso', '2025-10-31', 0),
            ('2025-10-30', 'Brother', 'HL-L2350DW', 'PRN010', 'Impresora', 'Parpadeo de luces', 'Resetear firmware', 20.00, 'Marco', 'Listo', '2025-10-30', 1),
            ('2025-11-01', 'HP', 'ZBook Fury 17', 'LPT011', 'Laptop', 'Mantenimiento y optimización', 'Actualización de SO', 75.00, 'Marco', 'Entregado', '2025-11-02', 0),
            ('2025-11-05', 'Epson', 'L8050', 'PRN011', 'Impresora', 'Error de impresión de fotos', 'Calibración de color', 40.00, 'Maji', 'Pendiente', '2025-11-10', 0),
            ('2025-11-08', 'Dell', 'Alienware m18', 'LPT012', 'Laptop', 'Reparación de bisagra', 'Cambio de carcasa', 110.00, 'Marco', 'En Proceso', '2025-11-15', 0),
            ('2025-11-12', 'Canon', 'Maxify MB2720', 'PRN012', 'Impresora', 'Falla de escaneo', 'Reemplazo de sensor', 60.00, 'Maji', 'Listo', '2025-11-14', 1),
            ('2025-11-15', 'Lenovo', 'Legion Pro', 'LPT013', 'Laptop', 'Sobrecalentamiento extremo', 'Limpieza y cambio de fan', 80.00, 'Marco', 'Entregado', '2025-11-17', 1),
            ('2025-11-18', 'HP', 'DesignJet T200', 'PLOT001', 'Plotter', 'No reconoce papel', 'Ajuste de sensor', 150.00, 'Maji', 'Pendiente', '2025-11-25', 0),
            ('2025-11-22', 'Samsung', 'SCX-3405', 'PRN013', 'Impresora', 'Falta de tóner', 'Venta y recarga', 15.00, 'Marco', 'Listo', '2025-11-22', 0),
            ('2025-11-26', 'Apple', 'iMac 27"', 'PC001', 'PC', 'Cambio de disco duro', 'Instalar SSD y macOS', 200.00, 'Maji', 'En Proceso', '2025-12-03', 0),
            ('2025-11-28', 'Brother', 'DCP-T720DW', 'PRN014', 'Impresora', 'Error general', 'Revisión de placa lógica', 90.00, 'Marco', 'Pendiente', '2025-12-05', 0),
            ('2025-12-01', 'Dell', 'OptiPlex 3000', 'PC002', 'PC', 'Instalar software de contabilidad', 'Instalación y configuración', 40.00, 'Maji', 'Entregado', '2025-12-01', 0),
            ('2025-12-05', 'Acer', 'Swift 3', 'LPT014', 'Laptop', 'Recuperación de datos', 'Acceso a datos de disco dañado', 250.00, 'Marco', 'En Proceso', '2025-12-10', 1),
        ]
        
        for data in seed_data:
             try:
                cursor.execute("""
                    INSERT INTO equipos (fecha_ingreso, marca, modelo, serie, tipo_equipo, danho, necesidad_cliente, 
                                        valor_estimado, tecnico_asignado, estado, fecha_entrega_estimada, es_emergencia)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, data)
             except sqlite3.IntegrityError:
                 pass 

    conn.commit()
    conn.close()

# --- Funciones de Lógica de Negocio ---

def autenticar(conn, username, password):
    """
    CORRECCIÓN: Ahora devuelve el username si la autenticación es exitosa, 
    permitiendo la comprobación de roles (admin) en el menú principal.
    """
    cursor = conn.cursor()
    # Consulta Parametrizada: Previene Inyección SQL
    cursor.execute("SELECT password_hash FROM users WHERE username = ?", (username,))
    
    user_record = cursor.fetchone()
    if user_record and check_password(user_record['password_hash'], password):
        return username # Retorna el username para el chequeo de permisos
    return None

def registrar_usuario(conn):
    """Permite al administrador registrar un nuevo usuario con validación de contraseña."""
    print("\n--- REGISTRO DE NUEVO USUARIO ---")
    username = input("Nuevo nombre de usuario: ")
    
    while True:
        password = getpass.getpass("Nueva contraseña (Debe ser segura, use símbolos): ")
        if is_password_secure(password):
            break
        else:
            print("❌ ERROR: La contraseña no es segura.")
            print("Requisitos: Mínimo 8 caracteres, Mayúsculas, Minúsculas, Números y Símbolos.")
    
    hashed_pw = hash_password(password)
    cursor = conn.cursor()
    try:
        # Consulta parametrizada para el INSERT
        cursor.execute("INSERT INTO users (username, password_hash) VALUES (?, ?)", 
                       (username, hashed_pw))
        conn.commit()
        print(f"✅ Usuario '{username}' registrado con éxito.")
    except sqlite3.IntegrityError:
        print(f"❌ ERROR: El nombre de usuario '{username}' ya existe.")

def registrar_equipo(conn, tecnico):
    """Registra un nuevo ingreso de equipo al taller."""
    print("\n--- REGISTRO DE NUEVO EQUIPO ---")
    
    fecha_ingreso = input("Fecha de Ingreso (YYYY-MM-DD): ")
    marca = input("Marca: ")
    modelo = input("Modelo: ")
    serie = input("Número de Serie (Único): ")
    tipo_equipo = input("Tipo de Equipo (Laptop/Impresora/Otro): ")
    danho = input("Daño reportado: ")
    necesidad = input("Necesidad/Requerimiento del Cliente: ")
    
    while True:
        try:
            valor = float(input("Valor Estimado de Arreglo (USD): "))
            break
        except ValueError:
            print("Valor inválido. Intente de nuevo.")

    fecha_estimada = input("Fecha de Entrega Estimada (YYYY-MM-DD): ")
    emergencia = input("¿Es Emergencia? (si/no): ").lower() == 'si'
    estado = 'Pendiente'
    
    try:
        conn.execute("""
            INSERT INTO equipos (fecha_ingreso, marca, modelo, serie, tipo_equipo, danho, necesidad_cliente, 
                                valor_estimado, tecnico_asignado, estado, fecha_entrega_estimada, es_emergencia)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (fecha_ingreso, marca, modelo, serie, tipo_equipo, danho, necesidad, valor, 
              tecnico, estado, fecha_estimada, emergencia))
        conn.commit()
        print(f"✅ Equipo {marca} {modelo} (Serie: {serie}) registrado con éxito. Asignado a {tecnico}.")
    except sqlite3.IntegrityError:
        print(f"❌ ERROR: Ya existe un equipo con el número de serie {serie}.")

def desplegar_informe(conn):
    """Genera un informe detallado y un resumen para facturación."""
    print("\n" + "="*80)
    print("                      📄 INFORME Y TRAZABILIDAD DE SERVICIOS MediCompu                      ")
    print("="*80)
    
    cursor = conn.cursor()
    cursor.execute("""
        SELECT 
            fecha_ingreso, marca, modelo, serie, danho, necesidad_cliente, 
            valor_estimado, tecnico_asignado, estado, fecha_entrega_estimada, es_emergencia
        FROM equipos
        ORDER BY fecha_ingreso DESC
    """)
    
    registros = cursor.fetchall()
    total_equipos = len(registros)
    
    equipos_listos = sum(1 for r in registros if r['estado'] == 'Listo')
    equipos_pendientes = sum(1 for r in registros if r['estado'] in ('Pendiente', 'En Proceso'))
    
    print(f"| Total de Registros: {total_equipos} | Listos para Entrega/Facturar: {equipos_listos} | Pendientes: {equipos_pendientes}")
    print("-" * 80)
    
    if not registros:
        print("No hay registros de equipos para mostrar.")
    else:
        for r in registros:
            emergencia_tag = "🚨 EMERGENCIA" if r['es_emergencia'] else ""
            print(f"[{r['estado']}] {r['fecha_ingreso']} - {r['marca']} {r['modelo']} ({r['serie']}) {emergencia_tag}")
            print(f"  - Técnico: {r['tecnico_asignado']} | Valor Est.: ${r['valor_estimado']:.2f} | Entrega Est.: {r['fecha_entrega_estimada']}")
            print(f"  - Daño/Necesidad: {r['danho']} / {r['necesidad_cliente']}")
            print("-" * 80)

def simular_ataque_sql_injection():
    """Demuestra la robustez del sistema de autenticación contra SQL Injection."""
    conn = get_db_connection()
    
    print("\n" + "~"*60)
    print("--- 4. SIMULACIÓN DE ATAQUE HACKER (SQL INJECTION) ---")
    print("~"*60)
    
    # ESCENARIO 3: Login Incorrecto (Control de Acceso)
    print("\n--- 3. Intentando login con password incorrecto ---")
    if autenticar(conn, "admin", "1234") is None: 
        print("✅ SISTEMA SEGURO: Rechazó la contraseña incorrecta.")
    else:
        print("❌ FALLO: Dejó entrar con clave errónea.")

    # ESCENARIO 4: La Prueba de Fuego (Inyección SQL)
    payload_hacker = "' OR '1'='1"
    
    print(f"\nHacker escribe en el campo de usuario: {payload_hacker}")
    print("Hacker escribe en el campo de contraseña: 'cualquiera'")
    
    resultado_ataque = autenticar(conn, payload_hacker, "cualquiera")
    
    if resultado_ataque is None:
        print("\n✅ ÉXITO DE SEGURIDAD: El sistema RECHAZÓ el intento de Inyección SQL.")
        print("La consulta parametrizada obligó al sistema a tratar el payload como un nombre de usuario literal.")
    else:
        print(f"\n❌ ¡FALLO CRÍTICO! El sistema fue vulnerado.")
        
    conn.close()

# --- Ejecución Principal ---

def main():
    """Función principal del sistema."""
    init_db() 
    conn = get_db_connection()
    
    print("\n" + "#"*80)
    print("               SISTEMA DE GESTIÓN TÉCNICA Y FACTURACIÓN MediCompu               ")
    print("                                (Versión 2.0 - Segura)                         ")
    print("#"*80)
    print(f"Base de Datos: SQLite3, Archivo: {DB_FILE}")
    
    # --- LOGIN Y AUTENTICACIÓN ---
    tecnico_actual = None
    while tecnico_actual is None:
        print("\n--- INICIO DE SESIÓN ---")
        username = input("Usuario: ")
        password = getpass.getpass("Contraseña: ") # getpass oculta la entrada

        # Autentica y CORRIGE el problema, devuelve el username si es correcto
        tecnico_actual = autenticar(conn, username, password)
        
        if tecnico_actual is not None:
            print(f"\n✨ ¡Bienvenido, {tecnico_actual}! Acceso concedido.")
            break
        else:
            print("❌ ERROR: Nombre de usuario o contraseña incorrectos. Rechazo de acceso.")
            
    # --- MENÚ PRINCIPAL DEL SISTEMA ---
    while True:
        print("\n--- Menú Principal MediCompu Marco Maji ---")
        print("1. Registrar Nuevo Equipo/Servicio")
        print("2. Desplegar Informe y Trazabilidad (Facturación)")
        print("3. Registrar Nuevo Usuario (Solo Admin)")
        print("4. Simular Ataque SQL Injection (Test de Seguridad)")
        print("5. Salir")
        
        opcion = input("Seleccione una opción: ")
        
        if opcion == '1':
            registrar_equipo(conn, tecnico_actual)
        elif opcion == '2':
            desplegar_informe(conn)
        elif opcion == '3':
            # Ahora la verificación de rol funciona correctamente
            if tecnico_actual == 'admin':
                registrar_usuario(conn)
            else:
                print("❌ Acceso denegado: Solo el administrador ('admin') puede crear usuarios.")
        elif opcion == '4':
            simular_ataque_sql_injection()
        elif opcion == '5':
            print("Cerrando el sistema. ¡Adiós! M.V.M.M")
            break
        else:
            print("Opción no válida. Intente de nuevo.")
            
    conn.close()

if __name__ == '__main__':
    main()