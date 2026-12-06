from django import forms
from django.utils import timezone
from .models import Autor, Livro, Emprestimo, Serie, Matricula


class AutorForm(forms.ModelForm):
    class Meta:
        model = Autor
        fields = ['nome', 'nacionalidade']


class LivroForm(forms.ModelForm):
    class Meta:
        model = Livro
        fields = [
            'titulo',
            'autor',
            'saga',
            'numero_volume',
            'categoria',
            'ano_escolar_minimo',
            'ano_publicacao',
            'quantidade_total',
            'quantidade_disponivel',
        ]


class EmprestimoForm(forms.ModelForm):
    # Campo extra apenas para filtrar os alunos por Série na interface
    filtro_serie = forms.ModelChoiceField(
        queryset=Serie.objects.all(),
        required=False,
        label="Filtrar por Série (Opcional)",
        empty_label="Todas as Séries",
        widget=forms.Select(attrs={'id': 'id_filtro_serie'})
    )

    class Meta:
        model = Emprestimo
        fields = ['livro', 'filtro_serie', 'matricula', 'data_devolucao_prevista']
        widgets = {
            'data_devolucao_prevista': forms.DateInput(attrs={'type': 'date'}),
        }

    def __init__(self, *args, **kwargs):
        serie_id = kwargs.pop('serie_id', None)
        super().__init__(*args, **kwargs)

        # Lista apenas livros que possuem exemplares em estoque
        self.fields['livro'].queryset = Livro.objects.filter(quantidade_disponivel__gt=0).select_related('autor')

        # Lista apenas matrículas ativas (filtradas pela série, se selecionada)
        matriculas_qs = Matricula.objects.filter(ativa=True, aluno__ativo=True).select_related('aluno', 'turma', 'turma__serie')
        if serie_id:
            matriculas_qs = matriculas_qs.filter(turma__serie_id=serie_id)
            self.fields['filtro_serie'].initial = serie_id

        self.fields['matricula'].queryset = matriculas_qs.order_by('aluno__nome')
        self.fields['matricula'].label = "Aluno"
        # Exibe apenas Nome do Aluno e Turma no dropdown (protegendo o número de matrícula)
        self.fields['matricula'].label_from_instance = (
            lambda obj: f"{obj.aluno.nome} ({obj.turma.serie.nome} - {obj.turma.nome})"
        )

    def clean_data_devolucao_prevista(self):
        data = self.cleaned_data.get('data_devolucao_prevista')
        if data and data < timezone.localdate():
            raise forms.ValidationError("A data prevista de devolução não pode estar no passado.")
        return data