# Architecture Blueprint

## Context

Документ описывает целевую структуру серверной части Django/DRF проекта для страховой компании.

Цель документа:
- зафиксировать структуру проекта;
- определить состав Django apps;
- описать основные модели и enums;
- закрепить матрицу прав;
- зафиксировать API map;
- выделить открытые вопросы до начала реализации доменной логики.

## Proposed Project Layout

```text
src/
  config/
    __init__.py
    settings/
      __init__.py
      base.py
      local.py
      test.py
      prod.py
    urls.py
    asgi.py
    wsgi.py
    api_router.py

  apps/
    common/
      models.py
      exceptions.py
      permissions.py
      pagination.py
      fields.py
    users/
      models.py
      managers.py
      admin.py
      serializers.py
      views.py
      urls.py
      services.py
    profiles/
      models.py
      serializers.py
      views.py
      urls.py
    products/
      models.py
      serializers.py
      views.py
      filters.py
      urls.py
    applications/
      models.py
      serializers.py
      views.py
      services.py
      permissions.py
      urls.py
    payments/
      models.py
      serializers.py
      views.py
      services.py
      urls.py
    policies/
      models.py
      serializers.py
      views.py
      services.py
      urls.py
    claims/
      models.py
      serializers.py
      views.py
      services.py
      urls.py
    uploads/
      models.py
      serializers.py
      views.py
      services.py
      urls.py
    references/
      models.py
      admin.py
      urls.py

  tests/
    factories/
    users/
    products/
    applications/
    payments/
    policies/
    claims/
    uploads/
```

## Django Apps

- `common`: shared base classes, exceptions, permissions, pagination, reusable API components.
- `users`: учетная запись пользователя, роли, статус, админское управление пользователями.
- `profiles`: расширенный клиентский профиль.
- `products`: страховые продукты, каталог, фильтрация, управление активностью.
- `applications`: заявки на страхование и их жизненный цикл.
- `payments`: платежи по заявкам и подтверждение оплаты.
- `policies`: выпущенные страховые полисы.
- `claims`: страховые случаи и workflow рассмотрения.
- `uploads`: загруженные документы и привязка к доменным сущностям.
- `references`: справочные данные, если категории и словари потребуется вынести в отдельные сущности.

## Domain Models

### `users.User`

- `id`
- `full_name`
- `email`
- `phone`
- `password`
- `role`
- `status`
- `created_at`
- `updated_at`

### `profiles.ClientProfile`

- `id`
- `user` (`OneToOne` -> `User`)
- `passport_data`
- `address`
- `birth_date`

### `products.InsuranceProduct`

- `id`
- `title`
- `description`
- `category`
- `base_price`
- `duration_months`
- `is_active`
- timestamps

### `applications.InsuranceApplication`

- `id`
- `client` (`FK` -> `User`)
- `product` (`FK` -> `InsuranceProduct`)
- `insured_object`
- `coverage_amount`
- `start_date`
- `end_date`
- `total_price`
- `status`
- `created_at`
- optional:
- `reviewed_by`
- `reviewed_at`
- `rejection_reason`

### `payments.Payment`

- `id`
- `application` (`FK` -> `InsuranceApplication`)
- `amount`
- `payment_date`
- `payment_status`
- `transaction_number`

### `policies.InsurancePolicy`

- `id`
- `application` (`OneToOne` -> `InsuranceApplication`)
- `policy_number`
- `issue_date`
- `valid_from`
- `valid_to`
- `status`
- `pdf_url`

### `claims.Claim`

- `id`
- `policy` (`FK` -> `InsurancePolicy`)
- `client` (`FK` -> `User`)
- `incident_date`
- `description`
- `status`
- `created_at`
- optional:
- `manager_comment`
- `resolved_at`
- `reviewed_by`

### `uploads.UploadedDocument`

- `id`
- `owner_type`
- `owner_id`
- `file_name`
- `file_path`
- `uploaded_at`

Предпочтительный вариант реализации:
- либо полиморфная привязка через generic relation;
- либо на первом этапе ограничение загрузок только для `Claim`.

## Status Enums

### `UserRole`

- `client`
- `manager`
- `admin`

Примечание:
- `guest` не хранится в БД, это состояние неавторизованного запроса.

### `UserStatus`

- `active`
- `blocked`

### `ApplicationStatus`

- `draft`
- `submitted`
- `under_review`
- `approved`
- `rejected`
- `paid`

### `PaymentStatus`

- `pending`
- `confirmed`
- `failed`
- `cancelled`

### `PolicyStatus`

- `active`
- `expired`
- `cancelled`

Опционально:
- `draft`, если полис потребуется создавать до подтверждения оплаты.

### `ClaimStatus`

- `submitted`
- `in_review`
- `approved`
- `rejected`
- `paid_out`

### `UploadOwnerType`

- `claim`
- `application`
- `policy`

## Permissions Matrix

| Resource / Action | Guest | Client | Manager | Admin |
|---|---|---:|---:|---:|
| Register / login | yes | yes | yes | yes |
| View product list/detail | yes | yes | yes | yes |
| Create/edit/archive products | no | no | no | yes |
| View own profile | no | yes | yes | yes |
| Edit own profile | no | yes | yes | yes |
| View users list/detail | no | no | no | yes |
| Block/unblock users | no | no | no | yes |
| Create application | no | yes | no | no |
| View own applications | no | yes | no | no |
| Edit own draft application | no | yes | no | no |
| Submit own application | no | yes | no | no |
| Calculate price for own application | no | yes | no | no |
| View all applications | no | no | yes | yes |
| Approve/reject applications | no | no | yes | yes |
| Create payment for own approved app | no | yes | no | no |
| Confirm payment | no | yes | no | no |
| View own payments | no | yes | no | no |
| View own policies | no | yes | no | no |
| Download own policy | no | yes | no | no |
| View all policies | no | no | no | yes |
| Create claim for own policy | no | yes | no | no |
| View/edit own claim before review | no | yes | no | no |
| View all claims | no | no | yes | yes |
| Change claim status | no | no | yes | yes |
| Upload/delete own claim documents | no | yes | no | admin optional |
| Manage reference data | no | no | no | yes |

Примечания:
- менеджер не управляет пользователями и страховыми продуктами;
- администратор получает полный кросс-ресурсный доступ;
- клиентские операции должны быть ограничены object-level доступом к своим сущностям.

## API Map

### Auth

- `POST /api/auth/register`: регистрация клиента
- `POST /api/auth/login`: вход
- `POST /api/auth/logout`: выход
- `GET /api/auth/me`: текущий пользователь

### Profile / Users

- `GET /api/profile`: профиль текущего пользователя
- `PATCH /api/profile`: обновление профиля
- `GET /api/users`: список пользователей, только admin
- `GET /api/users/{id}`: детали пользователя, только admin
- `PATCH /api/users/{id}/status`: block/unblock, только admin

### Products

- `GET /api/products`: каталог, фильтры
- `GET /api/products/{id}`: детали продукта
- `POST /api/products`: создать продукт, только admin
- `PATCH /api/products/{id}`: обновить продукт, только admin
- `DELETE /api/products/{id}`: soft delete или deactivation, только admin

### Applications

- `POST /api/applications`: создать заявку
- `GET /api/applications`: список заявок текущего клиента
- `GET /api/applications/{id}`: детали своей заявки
- `PATCH /api/applications/{id}`: редактирование черновика
- `POST /api/applications/{id}/submit`: отправить на рассмотрение
- `POST /api/applications/{id}/calculate`: расчет стоимости
- `GET /api/admin/applications`: список всех заявок, manager/admin
- `PATCH /api/admin/applications/{id}/approve`: одобрить
- `PATCH /api/admin/applications/{id}/reject`: отклонить

### Payments

- `POST /api/payments`: создать платеж по заявке
- `GET /api/payments/{id}`: детали платежа
- `POST /api/payments/{id}/confirm`: подтверждение оплаты

Полезное расширение:
- `GET /api/payments?application_id=...`

### Policies

- `GET /api/policies`: полисы текущего клиента
- `GET /api/policies/{id}`: детали полиса
- `GET /api/policies/{id}/download`: скачать полис
- `GET /api/admin/policies`: все полисы, только admin

### Claims

- `POST /api/claims`: создать обращение
- `GET /api/claims`: список своих обращений
- `GET /api/claims/{id}`: детали обращения
- `PATCH /api/claims/{id}`: редактирование до перехода в `in_review`
- `GET /api/admin/claims`: список всех обращений, manager/admin
- `PATCH /api/admin/claims/{id}/status`: изменение статуса, manager/admin

### Uploads

- `POST /api/uploads`: загрузить файл
- `GET /api/uploads/{id}`: метаданные файла
- `DELETE /api/uploads/{id}`: удалить файл

## Assumptions and Open Questions

- Тип аутентификации в ТЗ не зафиксирован: session auth, JWT или token-based.
- Формула расчета `total_price` не описана, нужен отдельный business rule set.
- Категория продукта может остаться строкой или быть вынесена в справочник.
- Не зафиксировано, нужен ли soft delete для пользователей, продуктов и claims.
- `UploadedDocument` описан как универсальная сущность, но в минимальной реализации обязателен хотя бы для `Claim`.
- Требуется уточнение, нужен ли отдельный комментарий менеджера к заявке, а не только к claim.
- Момент выпуска полиса логично привязать к `Payment.confirm`.
- Для `/api/profile` стоит определить, применяется ли endpoint только к клиенту или к любому авторизованному пользователю.

## Recommended Next Step

Следующий этап реализации:
- создать доменные apps по этой структуре;
- завести custom user model и базовые enums;
- подключить модели `User`, `ClientProfile`, `InsuranceProduct`, `InsuranceApplication`;
- после этого переходить к claims, payments и policy issuance workflow.
