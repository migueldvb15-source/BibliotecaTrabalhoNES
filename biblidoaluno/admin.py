from django.contrib import admin
from .models import Autor, Livro, Saga, Emprestimo, Serie, Turma, Aluno, Matricula


@admin.register(Saga)
class SagaAdmin(admin.ModelAdmin):
    list_display = ('nome', 'slug')
    search_fields = ('nome',)
    prepopulated_fields = {'slug': ('nome',)}


@admin.register(Livro)
class LivroAdmin(admin.ModelAdmin):
    list_display = ('titulo', 'saga', 'numero_volume', 'autor', 'categoria', 'quantidade_disponivel', 'quantidade_total', 'disponivel')
    list_filter = ('categoria', 'saga', 'ano_escolar_minimo')
    search_fields = ('titulo', 'autor__nome', 'saga__nome')
    prepopulated_fields = {'slug': ('titulo',)}


@admin.register(Serie)
class SerieAdmin(admin.ModelAdmin):
    list_display = ('nome', 'ordem')
    ordering = ('ordem', 'nome')


@admin.register(Turma)
class TurmaAdmin(admin.ModelAdmin):
    list_display = ('nome', 'serie')
    list_filter = ('serie',)
    search_fields = ('nome', 'serie__nome')


class MatriculaInline(admin.TabularInline):
    model = Matricula
    extra = 1


@admin.register(Aluno)
class AlunoAdmin(admin.ModelAdmin):
    list_display = ('nome', 'ativo')
    list_filter = ('ativo',)
    search_fields = ('nome',)
    inlines = [MatriculaInline]


@admin.register(Matricula)
class MatriculaAdmin(admin.ModelAdmin):
    list_display = ('aluno', 'numero_matricula', 'turma', 'ano_letivo', 'ativa')
    list_filter = ('ano_letivo', 'ativa', 'turma__serie', 'turma')
    search_fields = ('aluno__nome', 'numero_matricula')


@admin.register(Emprestimo)
class EmprestimoAdmin(admin.ModelAdmin):
    list_display = ('livro', 'matricula', 'data_emprestimo', 'data_devolucao_prevista', 'devolvido')
    list_filter = ('devolvido', 'data_emprestimo', 'matricula__turma__serie')
    search_fields = ('livro__titulo', 'matricula__aluno__nome', 'matricula__numero_matricula')


admin.site.register(Autor)