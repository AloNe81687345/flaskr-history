Flaskr с историей редактирования публикаций
===========================================

Учебный блог Flaskr из руководства Flask, дополненный модулем истории
редактирования. Исходное приложение взято из репозитория `pallets/flask`_
(каталог ``examples/tutorial``), лицензия исходного проекта сохранена в файле
``LICENSE.txt``.

.. _pallets/flask: https://github.com/pallets/flask/tree/main/examples/tutorial


Что делает модуль
-----------------

* Перед изменением статьи сохраняет её прежние заголовок и текст, дату
  изменения и идентификатор публикации в таблицу ``post_history``.
* Не создаёт запись, если заголовок и текст не изменились.
* Показывает автору список старых версий: ``/<id>/history``.
* Показывает автору одну старую версию: ``/<id>/history/<version_id>``.
* Удаляет историю вместе со статьёй.

Код модуля находится в ``flaskr/history.py``, маршруты - в ``flaskr/blog.py``,
тесты - в ``tests/test_history.py``.


Установка и запуск (Windows)
----------------------------

.. code-block:: text

    > git clone https://github.com/AloNe81687345/flaskr-history
    > cd flaskr-history
    > py -3 -m venv .venv
    > .venv\Scripts\activate
    > pip install -e .[test]
    > flask --app flaskr init-db
    > flask --app flaskr run --debug

Приложение откроется по адресу http://127.0.0.1:5000.

Команда ``init-db`` создаёт таблицы заново и удаляет все имеющиеся данные.


Тесты
-----

.. code-block:: text

    > pytest
