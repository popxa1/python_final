from rest_framework import serializers
from .models import Author, Book, Review

class AuthorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Author
        fields = '__all__'

class BookSerializer(serializers.ModelSerializer):
    author_name = serializers.ReadOnlyField(source='author.name')
    average_rating = serializers.ReadOnlyField()

    class Meta:
        model = Book
        fields = ['id', 'title', 'description', 'price', 'stock', 'author', 'author_name', 'average_rating', 'created_at']

class ReviewSerializer(serializers.ModelSerializer):
    user_email = serializers.ReadOnlyField(source='user.email')

    class Meta:
        model = Review
        fields = ['id', 'book', 'user_email', 'rating', 'comment', 'created_at']
        read_only_fields = ['user']

    def validate_rating(self, value):
        if value < 1 or value > 5:
            raise serializers.ValidationError("რეიტინგი უნდა იყოს 1-დან 5-მდე!")
        return value