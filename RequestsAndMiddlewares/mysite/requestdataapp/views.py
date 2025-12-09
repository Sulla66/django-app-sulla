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


def handle_file_upload(request: HttpRequest) ->HttpResponse:
    if request.method == "POST" and request.FILES.get("myfile"):
        myfile = request.FILES["myfile"]
        fs = FileSystemStorage()
        filename = fs.save(myfile.name, myfile)
        print("saved file", filename)

    return render(request, "requestdataapp/file-upload.html")


def upload_file_with_limit(request: HttpRequest) -> JsonResponse:
    MAX_FILE_SIZE = 1 * 1024 * 1024

    if request.method == "POST" and request.FILES.get("myfile"):
        myfile = request.FILES["myfile"]

        if myfile.size > MAX_FILE_SIZE:
            return JsonResponse({
                'error': 'Файл слишком большой. Максимальный размер: 1 МБ',
                'uploaded_size': myfile.size,
                'max_allowed': MAX_FILE_SIZE
            }, status=400)

        import os
        save_dir = os.path.join('requestdataapp', 'uploads')
        os.makedirs(save_dir, exist_ok=True)

        file_name = myfile.name
        save_path = os.path.join(save_dir, file_name)

        counter = 1
        name, ext = os.path.splitext(file_name)
        while os.path.exists(save_path):
            new_name = f"{name}_{counter}{ext}"
            save_path = os.path.join(save_dir, new_name)
            counter += 1

        with open(save_path, 'wb+') as destination:
            for chunk in myfile.chunks():
                destination.write(chunk)

        return JsonResponse({
            'success': True,
            'message': 'Файл успешно загружен',
            'file_name': os.path.basename(save_path),
            'file_size': myfile.size,
            'saved_path': save_path
        })

    return JsonResponse({'error': 'Неверный метод запроса или файл не найден'},
                        status=400)
