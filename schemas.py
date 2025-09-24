from pydantic import BaseModel, Field, PositiveInt


# Esquema para validar la creacion de productos de los datos que llegan desde el front
class CreateProduct(BaseModel):
    sku: str = Field(min_length=3, max_length=3)
    name: str = Field(min_length=3, max_length=75)
    price: float
    category_id: PositiveInt = Field(ge=1, description="ID de la categoría a la que pertenece el producto")


class UpdateProduct(BaseModel):
    name: str = Field(min_length=3, max_length=75)
    price: float
    category_id: PositiveInt = Field(ge=1, description="ID de la categoría a la que pertenece el producto")

class CreateCategory(BaseModel):
    name: str = Field(min_length=3, max_length=50, description="Nombre de la categoría")

class UpdateCategory(BaseModel):
    name: str = Field(min_length=3, max_length=50, description="Nuevo nombre de la categoría")
