import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from biblidoaluno.models import Autor, Livro

def popular():
    # 1. Cadastrar Autores (get_or_create evita duplicar se rodar duas vezes)
    machado, _ = Autor.objects.get_or_create(nome="Machado de Assis", defaults={"nacionalidade": "Brasileira"})
    verne, _ = Autor.objects.get_or_create(nome="Júlio Verne", defaults={"nacionalidade": "Francesa"})
    orwell, _ = Autor.objects.get_or_create(nome="George Orwell", defaults={"nacionalidade": "Britânica"})
    tolkien, _ = Autor.objects.get_or_create(nome="John Ronald Reuel Tolkien", defaults={"nacionalidade": "Sul Africana"})
    peterson, _ = Autor.objects.get_or_create(nome="Andrew Peterson", defaults={"nacionalidade": "Norte Americana"})

    # 2. Lista de Livros para inserir
    livros = [
        {
            "titulo": "Dom Casmurro",
            "autor": machado,
            "categoria": "Ficcao",
            "ano_escolar_minimo": "9EF",
            "ano_publicacao": 1899,
        },
        {
            "titulo": "A Volta ao Mundo em 80 Dias",
            "autor": verne,
            "categoria": "Ficcao",
            "ano_escolar_minimo": "6EF",
            "ano_publicacao": 1872,
        },
        {
            "titulo": "1984",
            "autor": orwell,
            "categoria": "Ficcao",
            "ano_escolar_minimo": "1EM",
            "ano_publicacao": 1949,
        },
        {
            "titulo": "O Hobbit",
            "autor": tolkien,
            "categoria": "Ficcao",
            "ano_escolar_minimo": "7EF",
            "ano_publicacao": 1937,
        },
        {
            "titulo": "A Saga Wingfeather - Nos Limites do Mar Sombrio da Escuridão",
            "autor": peterson,
            "categoria": "Ficcao",
            "ano_escolar_minimo": "6EF",
            "ano_publicacao": 2008,
        },
        ]

    for dados in livros:
        livro, criado = Livro.objects.get_or_create(
            titulo=dados["titulo"],
            defaults=dados
        )
        if criado:
            print(f"✅ Cadastrado: {livro.titulo} (slug: {livro.slug})")
        else:
            print(f"ℹ️ Já existia: {livro.titulo}")

if __name__ == "__main__":
    popular()