from django.db import models
from django.db.models import Exists, F, OuterRef, Q
from django.urls import reverse
from django.utils.text import slugify


class ProdutoQuerySet(models.QuerySet):
    def a_venda(self):
        tem_variacao = Exists(Variacao.objects.filter(produto=OuterRef('pk')))
        return self.filter(tem_variacao, ativo=True).prefetch_related('variacoes')

    def buscar(self, termo):
        return self.filter(
            Q(nome__icontains=termo)
            | Q(slug__contains=slugify(termo) or termo)
            | Q(descricao_curta__icontains=termo)
            | Q(descricao_longa__icontains=termo)
        )


class Produto(models.Model):
    nome = models.CharField(max_length=120)
    slug = models.SlugField(max_length=120, unique=True)
    descricao_curta = models.CharField('descrição curta', max_length=255)
    descricao_longa = models.TextField('descrição longa')
    imagem = models.ImageField(upload_to='produtos/%Y/%m/', blank=True)
    ativo = models.BooleanField('à venda', default=True)

    objects = ProdutoQuerySet.as_manager()

    class Meta:
        ordering = ['-id']

    def __str__(self):
        return self.nome

    def get_absolute_url(self):
        return reverse('produto:detalhe', args=[self.slug])

    @property
    def oferta(self):
        return min(self.variacoes.all(), key=lambda variacao: variacao.preco_atual, default=None)


class Variacao(models.Model):
    produto = models.ForeignKey(Produto, on_delete=models.CASCADE, related_name='variacoes')
    nome = models.CharField(max_length=50)
    preco = models.DecimalField('preço', max_digits=10, decimal_places=2)
    preco_promocional = models.DecimalField(
        'preço promocional', max_digits=10, decimal_places=2, null=True, blank=True
    )
    estoque = models.PositiveIntegerField(default=0)

    class Meta:
        verbose_name = 'variação'
        verbose_name_plural = 'variações'
        ordering = ['id']
        constraints = [
            models.UniqueConstraint(
                fields=['produto', 'nome'],
                name='variacao_nome_unico',
                violation_error_message='Este produto já tem uma variação com este nome.',
            ),
            models.CheckConstraint(
                condition=Q(preco__gt=0),
                name='variacao_preco_positivo',
                violation_error_message='O preço precisa ser maior que zero.',
            ),
            models.CheckConstraint(
                condition=Q(preco_promocional__isnull=True)
                | Q(preco_promocional__gt=0, preco_promocional__lt=F('preco')),
                name='variacao_promocao_menor_que_preco',
                violation_error_message='A promoção precisa ser menor que o preço.',
            ),
        ]

    def __str__(self):
        return f'{self.produto} ({self.nome})'

    @property
    def preco_atual(self):
        return self.preco if self.preco_promocional is None else self.preco_promocional
