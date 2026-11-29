from django.contrib import admin
from .models import MockTest, TestAttempt, TestResponse


class TestResponseInline(admin.TabularInline):
    model = TestResponse
    extra = 0
    readonly_fields = ('question', 'question_order', 'response_data', 'status', 'is_correct', 'marks_obtained', 'negative_marks_applied', 'updated_at')
    can_delete = False


@admin.register(MockTest)
class MockTestAdmin(admin.ModelAdmin):
    list_display = ('test_id', 'title', 'exam', 'test_type', 'duration_mins', 'total_questions', 'total_marks', 'is_active')
    list_filter = ('exam', 'test_type', 'is_active')
    search_fields = ('test_id', 'title', 'overview')
    filter_horizontal = ('questions',)


@admin.register(TestAttempt)
class TestAttemptAdmin(admin.ModelAdmin):
    list_display = (
        'id', 'test', 'exam', 'status', 'marks_obtained', 'total_marks_available',
        'correct_count', 'incorrect_count', 'accuracy_percentage', 'is_evaluated', 'completed_at'
    )
    list_filter = ('status', 'is_evaluated', 'exam')
    search_fields = ('test__test_id', 'test__title')
    readonly_fields = (
        'total_marks_available', 'marks_obtained', 'total_questions', 'correct_count',
        'incorrect_count', 'unanswered_count', 'attempted_count', 'accuracy_percentage',
        'is_evaluated', 'evaluated_at'
    )
    inlines = [TestResponseInline]


@admin.register(TestResponse)
class TestResponseAdmin(admin.ModelAdmin):
    list_display = ('attempt', 'question_order', 'question', 'status', 'is_correct', 'marks_obtained', 'negative_marks_applied', 'updated_at')
    list_filter = ('status', 'is_correct', 'attempt__test__exam')
    search_fields = ('attempt__test__test_id', 'question__question_text')
