# Importa os tipos do Django usados para declarar tabelas e campos do banco.
from django.db import models
from tcc.validators import validate_phone

# Guarda as informações pessoais e profissionais exibidas no perfil.
class Perfil(models.Model):
    # Limita o nome ao tamanho aceito pela coluna de texto do banco.
    nome = models.CharField(max_length=100)
    # Valida formato de e-mail e impede que dois perfis usem o mesmo endereço.
    email = models.EmailField(unique=True)
    # Permite salvar uma apresentação longa e deixa o campo opcional.
    bio = models.TextField(blank=True)
    # Guarda um endereço externo de imagem sem obrigar o preenchimento.
    foto_url = models.URLField(blank=True)
    # Guarda telefone como texto para aceitar sinais e formatos variados.
    telefone = models.CharField(max_length=20, blank=True, validators=[validate_phone])
    # Guarda um endereço completo, que pode ocupar várias linhas.
    endereco = models.TextField(blank=True)
    # Liga o perfil a um cargo; se o cargo for apagado, preserva o perfil sem cargo.
    cargo = models.ForeignKey('Cargos_Salarios.cargo', on_delete=models.SET_NULL, null=True, blank=True)
    # Liga o perfil a um departamento e permite removê-lo sem apagar o perfil.
    departamento = models.ForeignKey('Cargos_Salarios.departamento', on_delete=models.SET_NULL, null=True, blank=True)

    # Exibe o nome da pessoa em listas e ferramentas administrativas do Django.
    def __str__(self):
        return self.nome
    
# Guarda a imagem enviada para um perfil específico.
class FotoPerfil(models.Model):
    # Garante uma única imagem por perfil e remove a imagem se o perfil for apagado.
    perfil = models.OneToOneField(Perfil, on_delete=models.CASCADE, related_name='foto')
    # Salva o arquivo na pasta de mídia destinada a fotos de perfil.
    imagem = models.ImageField(upload_to='fotos_perfil/')

    # Identifica a imagem pelo nome da pessoa a que ela pertence.
    def __str__(self):
        return f"Foto de {self.perfil.nome}"
    