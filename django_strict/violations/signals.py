"""
These checks cover Django signals and their receivers.

.. currentmodule:: django_strict.violations.signals

"""

from typing import final

from django_strict.violations.base import ASTViolation


@final
class SignalReceiverViolation(ASTViolation):
    """
    Forbid registering Django signal handlers with ``@receiver``.

    Reasoning:
        Signals can make code look loosely coupled while hiding dependencies
        between senders and receivers. This makes it harder to trace a call,
        change its behavior, or debug unexpected side effects.

    Solution:
        Whenever possible, call the handler directly from the service
        that owns the operation.

    Example::

        # Correct:
        def save_article(article):
            article.save()
            update_index(article)


        # Wrong:
        from django.db.models.signals import post_save
        from django.dispatch import receiver


        @receiver(post_save, sender=Article)
        def on_save(sender, instance, **kwargs):
            update_index(instance)

    See also:
        `Django guidance on signals
        <https://docs.djangoproject.com/en/stable/topics/signals/#signals>`__

    .. versionadded:: 0.1.0

    """

    code = 301
    error_template = 'Found Django signal registration with @receiver'
