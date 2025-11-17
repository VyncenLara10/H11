from pymongo import MongoClient
from bson import ObjectId

# Conectar
client = MongoClient('mongodb://localhost:27017/')
db = client['proyecto_beneficiarios']

print("=" * 60)
print("BASE DE DATOS: proyecto_beneficiarios")
print("=" * 60)

# ENCARGADOS
print("\n*** ENCARGADOS ***\n")
encargados = list(db.encargados.find())
for i, enc in enumerate(encargados, 1):
    print(f"{i}. {enc['nombre']}")
    print(f"   DPI: {enc['dpi']}")
    print(f"   Direccion: {enc['direccion']}")
    print(f"   ID: {enc['_id']}")
    print()

# PROYECTOS
print("\n*** PROYECTOS ***\n")
proyectos = list(db.proyectos.find())
for i, proy in enumerate(proyectos, 1):
    print(f"{i}. {proy['nombre']}")
    print(f"   Presupuesto: Q{proy['presupuesto']:,.2f}")
    print(f"   Fechas: {proy['fechaInicio']} a {proy['fechaFin']}")
    print(f"   Finalizado: {'Si' if proy['finalizado'] else 'No'}")
    print(f"   Encargado ID: {proy['encargado_id']}")
    
    # Mostrar familias
    familias = proy.get('familias', [])
    print(f"   Familias: {len(familias)}")
    for j, fam in enumerate(familias, 1):
        print(f"      {j}. ID: {fam.get('id', 'sin-id')[:8]}...")
        print(f"         Direccion: {fam['direccion']}")
        print(f"         Ingreso: Q{fam['ingresoMensual']:,.2f}")
    print()

# ESTADISTICAS
print("\n*** ESTADISTICAS ***\n")
print(f"Total Encargados: {db.encargados.count_documents({})}")
print(f"Total Proyectos: {db.proyectos.count_documents({})}")

pipeline = [
    {'$project': {'numFamilias': {'$size': '$familias'}}},
    {'$group': {'_id': None, 'total': {'$sum': '$numFamilias'}}}
]
result = list(db.proyectos.aggregate(pipeline))
total_familias = result[0]['total'] if result else 0
print(f"Total Familias: {total_familias}")

client.close()