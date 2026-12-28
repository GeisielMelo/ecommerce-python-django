import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
    ]

    operations = [
        migrations.CreateModel(
            name='Produto',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('nome', models.CharField(max_length=120)),
                ('slug', models.SlugField(max_length=120, unique=True)),
                ('descricao_curta', models.CharField(max_length=255, verbose_name='descrição curta')),
                ('descricao_longa', models.TextField(verbose_name='descrição longa')),
                ('imagem', models.ImageField(blank=True, upload_to='produtos/%Y/%m/')),
                ('ativo', models.BooleanField(default=True, verbose_name='à venda')),
            ],
            options={
                'ordering': ['-id'],
            },
        ),
        migrations.CreateModel(
            name='Variacao',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('nome', models.CharField(max_length=50)),
                ('preco', models.DecimalField(decimal_places=2, max_digits=10, verbose_name='preço')),
                ('preco_promocional', models.DecimalField(blank=True, decimal_places=2, max_digits=10, null=True, verbose_name='preço promocional')),
                ('estoque', models.PositiveIntegerField(default=0)),
                ('produto', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='variacoes', to='produto.produto')),
            ],
            options={
                'verbose_name': 'variação',
                'verbose_name_plural': 'variações',
                'ordering': ['id'],
                'constraints': [models.UniqueConstraint(fields=('produto', 'nome'), name='variacao_nome_unico', violation_error_message='Este produto já tem uma variação com este nome.'), models.CheckConstraint(condition=models.Q(('preco__gt', 0)), name='variacao_preco_positivo', violation_error_message='O preço precisa ser maior que zero.'), models.CheckConstraint(condition=models.Q(('preco_promocional__isnull', True), models.Q(('preco_promocional__gt', 0), ('preco_promocional__lt', models.F('preco'))), _connector='OR'), name='variacao_promocao_menor_que_preco', violation_error_message='A promoção precisa ser menor que o preço.')],
            },
        ),
    ]
