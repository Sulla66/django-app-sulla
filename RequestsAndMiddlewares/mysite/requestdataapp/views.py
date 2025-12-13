import os

from django.core.files.storage import FileSystemStorage
from django.http import HttpRequest, HttpResponse, JsonResponse
from django.shortcuts import render


def process_get_view(request: HttpRequest) -> HttpResponse:


    a = request.GET.get("a", "")
    b = request.GET.get("b", "")
    result = a + b
    context = {
        "a": a,
        "b": b,
        "result": result,
    }
    return render(request, "requestdataapp/request-query-params.html",
              context=context)


def user_form(request: HttpRequest) -> HttpResponse:
    return render (request, "requestdataapp/user-bio-form.html")


# def handle_file_upload(request: HttpRequest) ->HttpResponse:
#     if request.method == "POST" and request.FILES.get("myfile"):
#         myfile = request.FILES["myfile"]
#         fs = FileSystemStorage()
#         filename = fs.save(myfile.name, myfile)
#         print("saved file", filename)
#
#     return render(request, "requestdataapp/file-upload.html")


def handle_file_upload(request: HttpRequest) -> HttpResponse:
    MAX_FILE_SIZE = 1 * 1024 * 1024  # 1 МБ
    context = {}

    if request.method == "POST" and request.FILES.get("myfile"):
        myfile = request.FILES["myfile"]

        # Проверка размера файла
        if myfile.size > MAX_FILE_SIZE:
            context['error'] = f'Ошибка: файл слишком большой ({myfile.size} байт)'

        else:
            # Сохранение файла через FileSystemStorage
            fs = FileSystemStorage()

            # Генерация уникального имени файла
            file_name = myfile.name
            counter = 1
            name, ext = os.path.splitext(file_name)

            while fs.exists(file_name):
                file_name = f"{name}_{counter}{ext}"
                counter += 1

            filename = fs.save(file_name, myfile)
            context['success'] = True
            context['message'] = 'Файл успешно загружен'
            context['file_name'] = filename
            context['file_size'] = myfile.size

    return render(request, "requestdataapp/file-upload.html", context=context)
