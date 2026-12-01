from django.utils import timezone
import shop.products.models.question as question_module


def create_question(user, product, question):
    return question_module.Question.objects.create(
        user=user,
        product=product,
        question=question,
    )


def answer_question(question, answered_by, answer):
    question.answer = answer
    question.answered_by = answered_by
    question.answered_at = timezone.now()

    question.save(
        update_fields=[
            "answer",
            "answered_by",
            "answered_at",
        ]
    )

    return question


def delete_question(question):
    return question.delete()