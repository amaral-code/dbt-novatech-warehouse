{# O padrão do dbt junta o schema do perfil com o do modelo (estrela_limpo). Aqui vale só o do modelo. #}
{% macro generate_schema_name(custom_schema_name, node) -%}
    {{ custom_schema_name or target.schema }}
{%- endmacro %}
