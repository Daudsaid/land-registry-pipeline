{#
    dbt's default is <target dataset>_<custom schema>, e.g. dbt_dev_staging.
    This override uses the custom schema as-is: staging, marts.
    Models without a custom schema still go to the target dataset (dbt_dev).
#}
{% macro generate_schema_name(custom_schema_name, node) -%}

    {%- if custom_schema_name is none -%}
        {{ target.schema }}
    {%- else -%}
        {{ custom_schema_name | trim }}
    {%- endif -%}

{%- endmacro %}
