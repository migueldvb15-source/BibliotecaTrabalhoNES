from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from django.utils.text import slugify
from datetime import timedelta

class Autor(models.Model):
    nome = models.CharField(max_length=150, verbose_name="Nome do Autor")
    slug = models.SlugField(max_length=170, unique=True, null=True, blank=True, verbose_name="Slug (URL)")
    nacionalidade = models.CharField(max_length=80, blank=True, verbose_name="Nacionalidade")

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.nome)
            slug_candidato = base_slug
            contador = 1
            while Autor.objects.filter(slug=slug_candidato).exclude(pk=self.pk).exists():
                slug_candidato = f"{base_slug}-{contador}"
                contador += 1
            self.slug = slug_candidato
        super().save(*args, **kwargs)
    
    def __str__(self):
        return self.nome

class Saga(models.Model):
    nome = models.CharField(max_length=150, unique=True, verbose_name="Nome da Saga")
    slug = models.SlugField(max_length=170, unique=True, blank=True, verbose_name="Slug (URL)")
    descricao = models.TextField(blank=True, verbose_name="Sinopse / Descrição da Saga")

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.nome)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.nome
    
class Livro(models.Model):
    # Área para registrar categorias de livros com português correto
    CATEGORIAS = [
        ('Ficcao', 'Ficção'),
        ('Didatico', 'Didáticos'),
        ('Historia', 'História'),
        ('Geral', 'Geral'),
    ]

    FAIXAS_ESCOLARES = [
        ('1EF', '1º Ano - Ensino Fundamental'),
        ('2EF', '2º Ano - Ensino Fundamental'),
        ('3EF', '3º Ano - Ensino Fundamental'),
        ('4EF', '4º Ano - Ensino Fundamental'),
        ('5EF', '5º Ano - Ensino Fundamental'),
        ('6EF', '6º Ano - Ensino Fundamental'),
        ('7EF', '7º Ano - Ensino Fundamental'),
        ('8EF', '8º Ano - Ensino Fundamental'),
        ('9EF', '9º Ano - Ensino Fundamental'),
        ('1EM', '1º Ano - Ensino Médio'),
        ('2EM', '2º Ano - Ensino Médio'),
        ('3EM', '3º Ano - Ensino Médio'),
    ]

    titulo = models.CharField(max_length=200, verbose_name="Título")
    slug = models.SlugField(max_length=220, unique=True, blank=True, verbose_name="Slug (URL)")
    # Relacionamento 1: Livro pertence a um Autor (ForeignKey)
    autor = models.ForeignKey(Autor, on_delete=models.CASCADE, related_name="livros", verbose_name="Autor")
    saga = models.ForeignKey(
        Saga,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="volumes",
        verbose_name="Saga (Opcional)"
    )
    numero_volume = models.PositiveIntegerField(
        null=True,
        blank=True,
        verbose_name="Número do Volume"
    )
    categoria = models.CharField(max_length=50, choices=CATEGORIAS, default="Geral", verbose_name="Categoria")
    ano_escolar_minimo = models.CharField(
        max_length=3,
        choices=FAIXAS_ESCOLARES,
        default='1EF',
        verbose_name="Indicação Escolar Mínima"
    )
    ano_publicacao = models.IntegerField(verbose_name="Ano de Publicação")
    disponivel = models.BooleanField(default=True, verbose_name="Disponível")

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.titulo)
            slug_candidato = base_slug
            contador = 1
            while Livro.objects.filter(slug=slug_candidato).exclude(pk=self.pk).exists():
                slug_candidato = f"{base_slug}-{contador}"
                contador += 1
            self.slug = slug_candidato
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.titulo} ({self.autor.nome})"

class Emprestimo(models.Model):
    # Relacionamento 2: Empréstimo vinculado a um Livro (ForeignKey)
    livro = models.ForeignKey(Livro, on_delete=models.CASCADE, related_name="emprestimos", verbose_name="Livro")
    # Relacionamento 3: Bibliotecário/Usuário que registrou (ForeignKey com User)
    registrado_por = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    nome_aluno = models.CharField(max_length=120, verbose_name="Nome do Aluno")
    matricula_aluno = models.CharField(max_length=30, verbose_name="Matrícula")
    data_emprestimo = models.DateField(default=timezone.now, verbose_name="Data de Empréstimo")
    data_devolucao_prevista = models.DateField(verbose_name="Data Prevista de Devolução")
    devolvido = models.BooleanField(default=False, verbose_name="Devolvido")

    def save(self, *args, **kwargs):
        if not self.data_devolucao_prevista:
            self.data_devolucao_prevista = self.data_emprestimo + timedelta(days=7)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.livro.titulo} -> {self.nome_aluno}"

