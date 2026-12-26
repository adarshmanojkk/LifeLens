from django.db import transaction
from django.db.models.signals import pre_save, post_save, post_delete
from django.dispatch import receiver
from .models import JournalEntry


def remove_unused_photo(name, storage, using):

    def cleanup():
        if not JournalEntry.objects.using(using).filter(photo=name).exists():
            storage.delete(name)

    transaction.on_commit(cleanup, using=using, robust=True)


@receiver(post_delete, sender=JournalEntry)
def delete_photo(sender, instance, using, **kwargs):

    if instance.photo:
        remove_unused_photo(
            instance.photo.name,
            instance.photo.storage,
            using
        )


@receiver(pre_save, sender=JournalEntry)
def remember_old_photo(sender, instance, using, raw=False, **kwargs):

    instance._old_photo = None

    if instance.pk and not raw:

        instance._old_photo = (
            sender.objects.using(using)
            .filter(pk=instance.pk)
            .values_list('photo', flat=True)
            .first()
        )


@receiver(post_save, sender=JournalEntry)
def replace_photo(sender, instance, using, raw=False,
                  update_fields=None, **kwargs):

    if raw or (update_fields is not None and 'photo' not in update_fields):
        return

    old_photo = getattr(instance, '_old_photo', None)

    if old_photo and old_photo != instance.photo.name:

        remove_unused_photo(
            old_photo,
            instance.photo.storage,
            using
        )