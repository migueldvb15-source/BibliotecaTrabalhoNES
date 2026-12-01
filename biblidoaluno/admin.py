from django.contrib import admin
from .models import Autor, Livro, Saga, Emprestimo

@admin.register(Saga)
class SagaAdmin(admin.ModelAdmin):
    list_display = ('nome', 'slug')
    search_fields = ('nome',)
    prepopulated_fields = {'slug': ('nome',)}

@admin.register(Livro)
class LivroAdmin(admin.ModelAdmin):
    list_display = ('titulo', 'saga', 'numero_volume', 'autor', 'categoria', 'ano_escolar_minimo', 'disponivel')
    list_filter = ('disponivel', 'categoria', 'saga', 'ano_escolar_minimo')
    search_fields = ('titulo', 'autor__nome', 'saga__nome')
    prepopulated_fields = {'slug': ('titulo',)}

admin.site.register(Autor)
admin.site.register(Emprestimo)