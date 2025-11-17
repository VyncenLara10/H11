from pymongo import MongoClient
from datetime import datetime, timedelta
from bson import ObjectId
import uuid

# Conectar a MongoDB
print("Conectando a MongoDB...")
client = MongoClient('mongodb://localhost:27017/')
db = client['proyecto_beneficiarios']

# Limpiar colecciones existentes
print("Limpiando base de datos...")
db.encargados.delete_many({})
db.proyectos.delete_many({})

print("\n" + "="*60)
print("CREANDO DATOS DE EJEMPLO")
print("="*60)

# ENCARGADOS

print("\nInsertando encargados...")

encargados_data = [
    {
        "nombre": "Juan Carlos Pérez López",
        "direccion": "5ta Avenida 12-45 Zona 1, Quetzaltenango",
        "dpi": "2345678901234"
    },
    {
        "nombre": "María Luisa González Rodríguez",
        "direccion": "3ra Calle 8-30 Zona 3, Quetzaltenango",
        "dpi": "3456789012345"
    },
    {
        "nombre": "Roberto Antonio Morales Cruz",
        "direccion": "7ma Avenida 15-20 Zona 2, Quetzaltenango",
        "dpi": "4567890123456"
    },
    {
        "nombre": "Ana Patricia Hernández Soto",
        "direccion": "2da Calle 5-15 Zona 5, Quetzaltenango",
        "dpi": "5678901234567"
    },
    {
        "nombre": "Carlos Eduardo Ramírez García",
        "direccion": "10ma Avenida 3-50 Zona 4, Quetzaltenango",
        "dpi": "6789012345678"
    }
]

encargados_ids = []
for encargado in encargados_data:
    result = db.encargados.insert_one(encargado)
    encargados_ids.append(result.inserted_id)
    print(f"   - {encargado['nombre']}")

# PROYECTOS CON FAMILIAS EMBEBIDAS

print("\nInsertando proyectos con familias embebidas...")

fecha_actual = datetime.now()

# PROYECTO 1
proyecto1 = {
    "nombre": "Construcción de Viviendas Zona Rural",
    "fechaInicio": (fecha_actual - timedelta(days=180)).strftime("%Y-%m-%d"),
    "fechaFin": (fecha_actual + timedelta(days=180)).strftime("%Y-%m-%d"),
    "presupuesto": 250000.00,
    "finalizado": False,
    "encargado_id": str(encargados_ids[0]),
    "familias": [
        {
            "_id": str(uuid.uuid4()),
            "direccion": "Cantón El Mirador, Aldea San Marcos",
            "ingresoMensual": 2500.00
        },
        {
            "_id": str(uuid.uuid4()),
            "direccion": "Caserío La Esperanza, Aldea Santa María",
            "ingresoMensual": 1800.00
        },
        {
            "_id": str(uuid.uuid4()),
            "direccion": "Barrio Las Flores, Aldea San Juan",
            "ingresoMensual": 2200.00
        },
        {
            "_id": str(uuid.uuid4()),
            "direccion": "Cantón El Porvenir, Aldea El Carmen",
            "ingresoMensual": 1950.00
        }
    ]
}

db.proyectos.insert_one(proyecto1)
print(f"   - {proyecto1['nombre']}")
print(f"      -> {len(proyecto1['familias'])} familias beneficiadas")

# PROYECTO 2
proyecto2 = {
    "nombre": "Mejoramiento de Infraestructura Educativa",
    "fechaInicio": (fecha_actual - timedelta(days=90)).strftime("%Y-%m-%d"),
    "fechaFin": (fecha_actual + timedelta(days=270)).strftime("%Y-%m-%d"),
    "presupuesto": 180000.00,
    "finalizado": False,
    "encargado_id": str(encargados_ids[1]),
    "familias": [
        {
            "_id": str(uuid.uuid4()),
            "direccion": "Barrio El Centro, Aldea San Pedro",
            "ingresoMensual": 3200.00
        },
        {
            "_id": str(uuid.uuid4()),
            "direccion": "Caserío Los Pinos, Aldea Santiago",
            "ingresoMensual": 2800.00
        },
        {
            "_id": str(uuid.uuid4()),
            "direccion": "Cantón Santa Rosa, Aldea San Miguel",
            "ingresoMensual": 2100.00
        }
    ]
}

db.proyectos.insert_one(proyecto2)
print(f"   - {proyecto2['nombre']}")
print(f"      -> {len(proyecto2['familias'])} familias beneficiadas")

# PROYECTO 3
proyecto3 = {
    "nombre": "Programa de Agua Potable",
    "fechaInicio": (fecha_actual - timedelta(days=365)).strftime("%Y-%m-%d"),
    "fechaFin": (fecha_actual - timedelta(days=30)).strftime("%Y-%m-%d"),
    "presupuesto": 320000.00,
    "finalizado": True,
    "encargado_id": str(encargados_ids[2]),
    "familias": [
        {
            "_id": str(uuid.uuid4()),
            "direccion": "Cantón Las Flores, Aldea El Carmen",
            "ingresoMensual": 2100.00
        },
        {
            "_id": str(uuid.uuid4()),
            "direccion": "Caserío Los Pinos, Aldea San Pedro",
            "ingresoMensual": 1950.00
        },
        {
            "_id": str(uuid.uuid4()),
            "direccion": "Barrio San José, Aldea Santa Cruz",
            "ingresoMensual": 2800.00
        },
        {
            "_id": str(uuid.uuid4()),
            "direccion": "Cantón El Rosario, Aldea Santiago",
            "ingresoMensual": 2350.00
        },
        {
            "_id": str(uuid.uuid4()),
            "direccion": "Caserío Buenos Aires, Aldea San Miguel",
            "ingresoMensual": 1700.00
        }
    ]
}

db.proyectos.insert_one(proyecto3)
print(f"   - {proyecto3['nombre']}")
print(f"      -> {len(proyecto3['familias'])} familias beneficiadas")

# PROYECTO 4
proyecto4 = {
    "nombre": "Electrificación Rural Fase II",
    "fechaInicio": (fecha_actual - timedelta(days=150)).strftime("%Y-%m-%d"),
    "fechaFin": (fecha_actual + timedelta(days=90)).strftime("%Y-%m-%d"),
    "presupuesto": 420000.00,
    "finalizado": False,
    "encargado_id": str(encargados_ids[3]),
    "familias": [
        {
            "_id": str(uuid.uuid4()),
            "direccion": "Aldea Nueva Esperanza, Sector Norte",
            "ingresoMensual": 2600.00
        },
        {
            "_id": str(uuid.uuid4()),
            "direccion": "Caserío El Progreso, Zona Alta",
            "ingresoMensual": 2300.00
        }
    ]
}

db.proyectos.insert_one(proyecto4)
print(f"   - {proyecto4['nombre']}")
print(f"      -> {len(proyecto4['familias'])} familias beneficiadas")

# PROYECTO 5
proyecto5 = {
    "nombre": "Capacitación Vocacional Comunitaria",
    "fechaInicio": (fecha_actual - timedelta(days=60)).strftime("%Y-%m-%d"),
    "fechaFin": (fecha_actual + timedelta(days=300)).strftime("%Y-%m-%d"),
    "presupuesto": 95000.00,
    "finalizado": False,
    "encargado_id": str(encargados_ids[4]),
    "familias": [
        {
            "_id": str(uuid.uuid4()),
            "direccion": "Colonia La Reforma, Sector 1",
            "ingresoMensual": 3100.00
        },
        {
            "_id": str(uuid.uuid4()),
            "direccion": "Barrio San Antonio, Zona Central",
            "ingresoMensual": 2900.00
        },
        {
            "_id": str(uuid.uuid4()),
            "direccion": "Cantón El Triunfo, Aldea La Unión",
            "ingresoMensual": 2400.00
        },
        {
            "_id": str(uuid.uuid4()),
            "direccion": "Caserío Las Delicias, Aldea El Milagro",
            "ingresoMensual": 2750.00
        }
    ]
}

db.proyectos.insert_one(proyecto5)
print(f"   - {proyecto5['nombre']}")
print(f"      -> {len(proyecto5['familias'])} familias beneficiadas")

# PROYECTO 6 - Sin familias aún
proyecto6 = {
    "nombre": "Reforestación de Cuencas Hidrográficas",
    "fechaInicio": (fecha_actual + timedelta(days=30)).strftime("%Y-%m-%d"),
    "fechaFin": (fecha_actual + timedelta(days=395)).strftime("%Y-%m-%d"),
    "presupuesto": 156000.00,
    "finalizado": False,
    "encargado_id": str(encargados_ids[0]),
    "familias": []
}

db.proyectos.insert_one(proyecto6)
print(f"   - {proyecto6['nombre']}")
print(f"      -> {len(proyecto6['familias'])} familias beneficiadas (proyecto nuevo)")

# ESTADÍSTICAS

print("\n" + "="*60)
print("BASE DE DATOS INICIALIZADA CORRECTAMENTE")
print("="*60)

total_encargados = db.encargados.count_documents({})
total_proyectos = db.proyectos.count_documents({})
proyectos_activos = db.proyectos.count_documents({'finalizado': False})
proyectos_finalizados = db.proyectos.count_documents({'finalizado': True})

# Contar total de familias
pipeline = [
    {'$project': {'numFamilias': {'$size': '$familias'}}},
    {'$group': {'_id': None, 'total': {'$sum': '$numFamilias'}}}
]
result = list(db.proyectos.aggregate(pipeline))
total_familias = result[0]['total'] if result else 0

print(f"\nESTADISTICAS:")
print(f"   Encargados: {total_encargados}")
print(f"   Proyectos: {total_proyectos}")
print(f"      En Proceso: {proyectos_activos}")
print(f"      Finalizados: {proyectos_finalizados}")
print(f"   Familias Beneficiadas: {total_familias}")

# Presupuesto total
pipeline = [
    {'$group': {'_id': None, 'total': {'$sum': '$presupuesto'}}}
]
result = list(db.proyectos.aggregate(pipeline))
presupuesto_total = result[0]['total'] if result else 0

print(f"   Presupuesto Total: Q{presupuesto_total:,.2f}")

print("\n" + "="*60)
print("AHORA PUEDES EJECUTAR LA APLICACION:")
print("   python main.py")
print("="*60)

print("\nCreando índices...")
db.encargados.create_index('dpi', unique=True)
db.encargados.create_index('nombre')
db.proyectos.create_index('nombre')
db.proyectos.create_index('encargado_id')
db.proyectos.create_index('familias._id')

client.close()