# Reaproveita o modelo oficial de departamento para manter a mesma tabela.
from Cargos_Salarios.models import Departamento as DepartamentoOriginal


# Cria uma representação específica do app sem duplicar os dados no banco.
class Departamento(DepartamentoOriginal):
    # Ativa o modo proxy para mudar o uso do modelo, não o esquema da tabela.
    class Meta:
        # Informa ao Django que este modelo não deve criar uma nova tabela.
        proxy = True