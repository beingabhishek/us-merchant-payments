from .config_loader import ConfigLoader


def resolve_paths(
    environment_config,
    dataset_config,
    run_date
):

    catalog = environment_config["catalog"]

    schemas = environment_config["schemas"]

    volumes = environment_config["volumes"]

    control_schema = schemas["control"]

    source_directory = (
        dataset_config["source"]["directory"]
    )

    target_schema_key = (
        dataset_config["target"]["schema_key"]
    )

    target_schema = schemas[target_schema_key]

    target_table = dataset_config["target"]["table"]

    identifiers = [
        catalog,
        control_schema,
        source_directory,
        target_schema,
        target_table,
        *volumes.values()
    ]

    for identifier in identifiers:

        ConfigLoader.validate_identifier(
            identifier
        )

    volume_root = (
        f"/Volumes/{catalog}/{control_schema}"
    )

    source_root = (
        f"{volume_root}/"
        f"{volumes['landing']}/"
        f"{source_directory}"
    )

    return {

        "catalog": catalog,

        "source_root": source_root,

        "source_path": (
            f"{source_root}/"
            f"incoming/business_date={run_date}"
        ),

        "manifest_path": (
            f"{source_root}/"
            f"control/business_date={run_date}"
        ),

        "archive_path": (
            f"{volume_root}/"
            f"{volumes['archive']}/"
            f"{source_directory}/"
            f"business_date={run_date}"
        ),

        "reject_path": (
            f"{volume_root}/"
            f"{volumes['reject']}/"
            f"{source_directory}/"
            f"business_date={run_date}"
        ),

        "checkpoint_path": (
            f"{volume_root}/"
            f"{volumes['checkpoint']}/"
            f"{source_directory}/"
            f"{dataset_config['dataset']}"
        ),

        "target_schema": target_schema,

        "target_table": (
            f"{catalog}."
            f"{target_schema}."
            f"{target_table}"
        )
    }