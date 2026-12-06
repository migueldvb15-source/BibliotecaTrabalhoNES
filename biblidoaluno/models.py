from datetime import timedelta
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone
from django.utils.text import slugify


class Autor(models.Model):
    nome = models.CharField(max_length=150, db_index=True, verbose_name="Nome do Autor")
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

    titulo = models.CharField(max_length=200, db_index=True, verbose_name="Título")
    slug = models.SlugField(max_length=220, unique=True, blank=True, verbose_name="Slug (URL)")
    autor = models.ForeignKey(Autor, on_delete=models.CASCADE, related_name="livros", verbose_name="Autor")
    saga = models.ForeignKey(
        Saga,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="volumes",
        verbose_name="Saga (Opcional)"
    )
    numero_volume = models.PositiveIntegerField(null=True, blank=True, verbose_name="Número do Volume")
    categoria = models.CharField(max_length=50, choices=CATEGORIAS, default="Geral", db_index=True, verbose_name="Categoria")
    ano_escolar_minimo = models.CharField(
        max_length=3,
        choices=FAIXAS_ESCOLARES,
        default='1EF',
        verbose_name="Indicação Escolar Mínima"
    )
    ano_publicacao = models.IntegerField(verbose_name="Ano de Publicação")

    # Controle de estoque
    quantidade_total = models.PositiveIntegerField(default=1, verbose_name="Quantidade Total")
    quantidade_disponivel = models.PositiveIntegerField(default=1, verbose_name="Quantidade Disponível")

    @property
    def disponivel(self):
        return self.quantidade_disponivel > 0

    def clean(self):
        super().clean()
        if self.quantidade_disponivel > self.quantidade_total:
            raise ValidationError({
                'quantidade_disponivel': 'A quantidade disponível não pode ser maior que a quantidade total.'
            })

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


# --- ENTIDADES ACADÊMICAS NORMALIZADAS ---

class Serie(models.Model):
    nome = models.CharField(max_length=50, unique=True, verbose_name="Série")  # Ex: "1º Ano - Ensino Médio"
    ordem = models.PositiveSmallIntegerField(default=1, db_index=True, verbose_name="Ordem de Exibição")

    class Meta:
        ordering = ['ordem', 'nome']
        verbose_name = "Série"
        verbose_name_plural = "Séries"

    def __str__(self):
        return self.nome


class Turma(models.Model):
    serie = models.ForeignKey(Serie, on_delete=models.CASCADE, related_name="turmas", verbose_name="Série")
    nome = models.CharField(max_length=30, verbose_name="Turma")  # Ex: "Turma A", "1001"

    class Meta:
        unique_together = ('serie', 'nome')
        ordering = ['serie__ordem', 'nome']
        verbose_name = "Turma"
        verbose_name_plural = "Turmas"

    def __str__(self):
        return f"{self.serie.nome} - {self.nome}"


class Aluno(models.Model):
    nome = models.CharField(max_length=150, db_index=True, verbose_name="Nome Completo")
    ativo = models.BooleanField(default=True, db_index=True, verbose_name="Ativo")

    class Meta:
        ordering = ['nome']
        verbose_name = "Aluno"
        verbose_name_plural = "Alunos"

    def __str__(self):
        return self.nome


class Matricula(models.Model):
    aluno = models.ForeignKey(Aluno, on_delete=models.CASCADE, related_name="matriculas", verbose_name="Aluno")
    turma = models.ForeignKey(Turma, on_delete=models.PROTECT, related_name="matriculas", verbose_name="Turma")
    ano_letivo = models.PositiveIntegerField(default=2026, db_index=True, verbose_name="Ano Letivo")
    numero_matricula = models.CharField(max_length=30, unique=True, db_index=True, verbose_name="Número de Matrícula")
    ativa = models.BooleanField(default=True, db_index=True, verbose_name="Matrícula Ativa")

    class Meta:
        unique_together = ('aluno', 'ano_letivo')
        ordering = ['-ano_letivo', 'aluno__nome']
        verbose_name = "Matrícula"
        verbose_name_plural = "Matrículas"

    def __str__(self):
        return f"{self.aluno.nome} — {self.turma} ({self.ano_letivo})"


class Emprestimo(models.Model):
    livro = models.ForeignKey(Livro, on_delete=models.PROTECT, related_name="emprestimos", verbose_name="Livro")
    registrado_por = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Registrado por")
    matricula = models.ForeignKey(
        Matricula,
        on_delete=models.PROTECT,
        related_name="emprestimos",
        null=True,   # Mantido temporariamente para não quebrar empréstimos antigos na migração
        blank=True,
        verbose_name="Aluno / Matrícula"
    )
    data_emprestimo = models.DateField(default=timezone.localdate, verbose_name="Data de Empréstimo")
    data_devolucao_prevista = models.DateField(verbose_name="Data Prevista de Devolução")
    data_devolucao_real = models.DateField(null=True, blank=True, verbose_name="Data Real de Devolução")
    devolvido = models.BooleanField(default=False, db_index=True, verbose_name="Devolvido")

    def clean(self):
        super().clean()
        hoje = timezone.localdate()
        referencia = self.data_emprestimo or hoje

        if self.data_devolucao_prevista:
            if self.data_devolucao_prevista < hoje:
                raise ValidationError({
                    'data_devolucao_prevista': 'A data prevista de devolução não pode estar no passado.'
                })
            if self.data_devolucao_prevista < referencia:
                raise ValidationError({
                    'data_devolucao_prevista': 'A data prevista de devolução não pode ser anterior à data de empréstimo.'
                })

        if not self.pk and self.livro_id and self.livro.quantidade_disponivel <= 0:
            raise ValidationError({
                'livro': 'Não há exemplares disponíveis deste livro no estoque.'
            })

    def save(self, *args, **kwargs):
        if not self.data_devolucao_prevista:
            base = self.data_emprestimo or timezone.localdate()
            self.data_devolucao_prevista = base + timedelta(days=7)
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        nome = self.matricula.aluno.nome if self.matricula else "Sem matrícula"
        return f"{self.livro.titulo} -> {nome}"
