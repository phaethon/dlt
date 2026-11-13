import dataclasses
from starrocks.dialect import StarRocksDialect
from typing import Final, Dict, Any

from dlt.common.configuration import configspec

from dlt.common.destination.client import DestinationClientDwhWithStagingConfiguration
from dlt.destinations.impl.sqlalchemy.configuration import (
    SqlalchemyCredentials,
    SqlalchemyClientConfiguration
)

@configspec(init = False)
class StarrocksCredentials(SqlalchemyCredentials):
    drivername: str = "starrocks"
    http_port: int = 8040
    http_host: str = None

@configspec
class StarrocksClientConfiguration(SqlalchemyClientConfiguration, DestinationClientDwhWithStagingConfiguration):
    destination_type: Final[str] = dataclasses.field(default="starrocks", init=False, repr=False, compare=False)  # type: ignore[misc]
    credentials: StarrocksCredentials = None

    def get_dialect(self):
        return StarRocksDialect

    def get_backend_name(self):
        return "starrocks"

    def data_location(self) -> str:
        # dlt 1.32 SqlalchemyClientConfiguration.data_location() only treats
        # mysql/mssql/duckdb as "database is schema-like" and otherwise demands a
        # database in the connection string. StarRocks is MySQL-like: one
        # connection reads across every database, so the server is the location.
        if not self.credentials:
            self._no_data_location("the configuration has no connection string")
        server_location = self._server_location()
        if not server_location:
            self._no_data_location("the connection string identifies no host")
        return f"{self.get_backend_name()}://{server_location}"
