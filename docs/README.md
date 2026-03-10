# Technical documentation

## Mise-en-place

[Mise-en-place](https://mise.jdx.dev/) is used to manage tools version. All required tools are pinned to a version so we don't get version divergence between multiple laptops. To install tools:

```bash
mise trust -a && mise install
```

## Poe the poet

Poethepoet is used to have tasks so you're not having a headache while trying to run your component. No more `uv run fastapi dev src/app.py --reload` only `uv run poe dev`

All tasks are defined in the poe_tasks.toml.

## Alembic

Alembic is used to update database to newer version in case of:

- Adding new columns
- Deleting columns
- Every other update of your database schemas.

There's a poe task defined: **db:migrate**

To generate a new migration, no poe task only:

```bash
uv run alembic revision --autogenerate -m "your_message"
```


That's all folks!
