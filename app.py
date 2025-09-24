# importar framework de FastAPI
from fastapi import FastAPI, HTTPException, status
from fastapi.responses import HTMLResponse

# importar libreria de json para poder utilizar sus archivos
import json

# Schema para validar creacion de productos
from schemas import CreateProduct, UpdateProduct, CreateCategory, UpdateCategory

app = FastAPI()

# agregar configuracion
app.title = 'FastInventory'
app.description = 'REST API para administrar productos'
app.version = '1.0.0'


# Endpoint para mostrar pagina web
@app.get('/')
def home_page():
    html_content = '''
    Welcome to FastAPI
    '''
    return HTMLResponse(html_content)


# Endpoint para obtener productos
@app.get('/products')
def get_products():
    # Obtener los productos desde el archivo JSON
    with open(file='db.json', mode='r', encoding='utf-8') as db:
        # Aqui se encuentran todo el JSON
        data = json.load(db)

    # Extraer productos del JSON
    products = data['products']
    categories = data['categories']

    categories_by_id = {category['id']: category['name'] for category in categories}

    enriched_products = []

    for product in products:
        product_copy = product.copy()
        category_id = product_copy.get('category_id')
        product_copy['category_name'] = categories_by_id.get(category_id, 'Categoría Desconocida')
        enriched_products.append(product_copy)

    return enriched_products


# Endpoint para crear producto
@app.post('/products/create', status_code=status.HTTP_201_CREATED)
def create_product(product: CreateProduct):
    # Obtener los productos desde el archivo JSON
    with open(file='db.json', mode='r', encoding='utf-8') as db:
        # Aqui se encuentran todo el JSON
        data = json.load(db)

    # Extraer productos del JSON
    products = data['products']
    categories = data['categories']

    # Validar si el SKU ya existe
    for item in products:
        if item['sku'] == product.sku:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f'El SKU "{product.sku}" ya se encuentra registrado, intenta con otro.'
            )

    # Validar si la category_id existe
    if not any(cat['id'] == product.category_id for cat in categories):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f'La category_id "{product.category_id}" no existe.'
        )
    # Crear nuevo producto
    new_product = product.model_dump() 

    # Insertar nuevo producto en la lista de productos
    products.append(new_product)

    # Insertar lista de productos actualizada al JSON
    data['products'] = products

    with open(file='db.json', mode='w', encoding='utf-8') as db:
        # Aqui se encuentran todo el JSON
        json.dump(data, db, indent=2)

    return {'message': 'Producto registrado con éxito', 'product': new_product}


# Endpoint para actualizar producto
@app.put('/products/update/{sku}')
def update_product(sku: str, product: UpdateProduct):
    # Obtener los productos desde el archivo JSON
    with open(file='db.json', mode='r', encoding='utf-8') as db:
        # Aqui se encuentran todo el JSON
        data = json.load(db)

    # Extraer productos del JSON
    products = data['products']

    # Validar si el SKU ya existe, si existe actualizamos
    for index, item in enumerate(products):

        if item['sku'] == sku:
            
            # Actualizar producto
            item['name'] = product.name
            item['price'] = product.price 

            # Buscamos el producto en la lista por el indice y lo actualimos
            products[index] = item

            # Insertar producto actualizado en el JSON
            data['products'] = products

            with open(file='db.json', mode='w', encoding='utf-8') as db:
                # Actualizamos el JSON
                json.dump(data, db, indent=2)

            return {
                'message': 'Producto actualizado con exito',
                'product': item
            }

    # Este codigo se ejecuta si el for termina y no encuentra un producto por el sku
    return 'El producto no existe'


# Endpoint para eliminar producto
@app.delete('/products/delete/{sku}')
def delete_product(sku: str):
    # Obtener los productos desde el archivo JSON
    with open(file='db.json', mode='r', encoding='utf-8') as db:
        # Aqui se encuentran todo el JSON
        data = json.load(db)

    # Extraer productos del JSON
    products = data['products']

    for index, item in enumerate(products):

        if item['sku'] == sku:
            
            # Eliminar producto mediante el indice
            products.pop(index)

            # Actualizamos la lista de productos (habiendo eliminado uno)
            data['products'] = products

            with open(file='db.json', mode='w', encoding='utf-8') as db:
                # Actualizamos el JSON
                json.dump(data, db, indent=2)

            return f'El producto {sku} ha sido eliminado con exito'
        
    return 'El producto no existe'


# Endpoint para obtener todas las categorías
@app.get('/categories')
def get_categories():
    with open(file='db.json', mode='r', encoding='utf-8') as db:
        data = json.load(db)
    return data['categories']


# Endpoint para obtener una categoría por ID
@app.get('/categories/{category_id}')
def get_category_by_id(category_id: int):
    with open(file='db.json', mode='r', encoding='utf-8') as db:
        data = json.load(db)
        categories = data['categories']
    for category in categories:
        if category['id'] == category_id:
            return category
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f'La categoría con ID "{category_id}" no existe.'
    )

# Endpoint para crear una nueva categoría
@app.post('/categories/create', status_code=status.HTTP_201_CREATED)
def create_category(category: CreateCategory):
    with open(file='db.json', mode='r', encoding='utf-8') as db:
        data = json.load(db)
        categories = data['categories']

    # Generar un nuevo ID único para la categoría
    # Encuentra el ID máximo actual y súmale 1. Si no hay categorías, empieza en 1.
    new_id = max([cat['id'] for cat in categories], default=0) + 1

    # Validar si el nombre de la categoría ya existe
    for item in categories:
        if item['name'].lower() == category.name.lower():
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f'Ya existe una categoría con el nombre "{category.name}".'
            )

    new_category = {
        'id': new_id,
        'name': category.name
    }

    # Insertar nueva categoria en la lista de categorias
    categories.append(new_category)

    # Insertar lista de productos actualizada al JSON
    data['categories'] = categories

    with open(file='db.json', mode='w', encoding='utf-8') as db:
        # Aqui se encuentran todo el JSON
        json.dump(data, db, indent=2)

    return {'message': 'Categoría registrada con éxito', 'category': new_category}

# Endpoint para actualizar una categoría
@app.put('/categories/update/{category_id}')
def update_category(category_id: int, category: UpdateCategory):
    with open(file='db.json', mode='r', encoding='utf-8') as db:
        data = json.load(db)
        categories = data['categories']

    found_category = False
    for index, item in enumerate(categories):
        if item['id'] == category_id:
            # Validar si el nuevo nombre ya existe en otra categoría
            for other_item in categories:
                if other_item['id'] != category_id and other_item['name'].lower() == category.name.lower():
                    raise HTTPException(
                        status_code=status.HTTP_409_CONFLICT,
                        detail=f'Ya existe otra categoría con el nombre "{category.name}".'
                    )
            
            item['name'] = category.name
            categories[index] = item
            data['categories'] = categories
            with open(file='db.json', mode='w', encoding='utf-8') as db:
                json.dump(data, db, indent=2)
            found_category = True
            return {
                'message': 'Categoría actualizada con éxito',
                'category': item
            }

    if not found_category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f'La categoría con ID "{category_id}" no existe.'
        )

# Endpoint para eliminar una categoría
@app.delete('/categories/delete/{category_id}', status_code=status.HTTP_204_NO_CONTENT)
def delete_category(category_id: int):
    with open(file='db.json', mode='r', encoding='utf-8') as db:
        data = json.load(db)
        categories = data['categories']
        products = data['products']

    # Verificar si hay productos asociados a esta categoría
    if any(product.get('category_id') == category_id for product in products):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f'No se puede eliminar la categoría con ID "{category_id}" porque tiene productos asociados.'
        )

    initial_category_count = len(categories)
    categories = [item for item in categories if item['id'] != category_id]

    if len(categories) == initial_category_count:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f'La categoría con ID "{category_id}" no existe.'
        )
    
    data['categories'] = categories
    with open(file='db.json', mode='w', encoding='utf-8') as db:
        json.dump(data, db, indent=2)

    return # No content for 204