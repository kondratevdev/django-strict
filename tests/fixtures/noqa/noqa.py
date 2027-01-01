from django.contrib.contenttypes.fields import GenericForeignKey, GenericRelation
from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver


class Article(models.Model):
    title = models.CharField(max_length=200)
    comments = GenericRelation('Comment')  # noqa: DSG202

    class Meta:  # noqa: DSG106
        ordering = ['title']  # noqa: DSG103, DSG104
        managed = False  # noqa: DSG105

    def __init__(self, *args, **kwargs):  # noqa: DSG102
        super().__init__(*args, **kwargs)

    def save(self, *args, **kwargs):  # noqa: DSG101
        super().save(*args, **kwargs)


class Membership(models.Model):
    collection = models.ForeignKey('Collection', on_delete=models.CASCADE)
    article = models.ForeignKey(
        'Article',
        on_delete=models.DO_NOTHING,  # noqa: DSG205
        db_constraint=False,  # noqa: DSG203
    )


class Collection(models.Model):
    related = models.ManyToManyField('self')  # noqa: DSG206
    articles = models.ManyToManyField(
        Article,  # noqa: DSG201
        through=Membership,  # noqa: DSG201
    )


class Comment(models.Model):
    content_type = models.ForeignKey('contenttypes.ContentType', models.CASCADE)
    object_id = models.PositiveIntegerField()
    content_object = GenericForeignKey()  # noqa: DSG202


@receiver(post_save, sender=Article)  # noqa: DSG301
def notify_author(sender, instance, **kwargs):
    pass
