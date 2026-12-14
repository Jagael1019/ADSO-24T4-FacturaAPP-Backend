#Acá se define el modelo de la tabla categories en la base de datos, utilizando SQLAlchemy ORM.// Se utiliza SQLAlchemy para 
# mapear la tabla categories a una clase de Python, lo que permite interactuar con la base de datos de manera más sencilla y
#  orientada a objetos.

""" ORM: Object Relational Mapping (ORM) es una técnica de programación que permite interactuar con bases de datos 
relacionales utilizando objetos en lugar de escribir consultas SQL directamente. En lugar de trabajar con tablas y filas,
.En el contexto de SQLAlchemy, un ORM permite definir clases de Python que representan tablas en la base de datos,
 y cada instancia de estas clases representa una fila en la tabla correspondiente. SQLAlchemy"""

from sqlalchemy import Column, Integer, String  # Importación de tipos de datos para las columnas de la tabla
from src.models import Base #Importación de la clase Base desde el módulo models, que es la base para todas las clases de modelos en SQLAlchemy.


class Categories(Base):#Se crea la clase Categories que hereda de Base, lo que indica que esta clase representa
    #una tabla en la base de datos.

    __tablename__ = 'categories' #Los dos guiones bajos antes y después del nombre de la tabla indican que es un atributo especial de la clase.

    id = Column(Integer, primary_key=True)
    name = Column(String(255), nullable=False)
    description = Column(String(255), nullable=True)
    active = Column(Integer, default=1)  # 1 for active, 0 for inactive

    #Constructor de la clase Categories, que se utiliza para crear nuevas instancias de la clase.
    #  Se definen los atributos name y description, y se establece el valor predeterminado de active en 1 (activo).

    def __init__(self, name, description=None):
        self.name = name
        self.description = description
    
    def __repr__(self):
        return f"<Category(id={self.id}, name='{self.name}', description='{self.description}', active={self.active})>"