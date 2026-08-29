"""
kernel.config.validator
=======================
Validates a raw values dictionary and constructs a :class:`~kernel.config.base.KernelConfig`.

Responsibilities
----------------
* Catch Pydantic :class:`~pydantic.ValidationError` and re-raise as
  :class:`~kernel.config.exceptions.InvalidConfigurationException` with
  a human-readable message.
* Inject the :class:`~kernel.config.metadata.ConfigurationMetadata` record
  after the primary validation pass so that the metadata environment field
  always reflects the *resolved* environment.
"""

from __future__ import annotations

from pydantic import ValidationError

from kernel.config.base import KernelConfig
from kernel.config.environment import Environment
from kernel.config.exceptions import InvalidConfigurationException
from kernel.config.loader import ConfigLoader, SourceLabel


class ConfigValidator:
    """
    Validates raw configuration values and builds an immutable
    :class:`~kernel.config.base.KernelConfig`.
    """

    def validate(
        self,
        values: dict[str, object],
        sources: list[SourceLabel],
    ) -> KernelConfig:
        """
        Validate *values* and return a fully-populated :class:`KernelConfig`.

        Parameters
        ----------
        values:
            Raw field-name to value mapping produced by
            :class:`~kernel.config.loader.ConfigLoader`.
        sources:
            Source labels collected during loading; forwarded into the
            provenance metadata.

        Returns
        -------
        KernelConfig
            Frozen, validated configuration instance.

        Raises
        ------
        InvalidConfigurationException
            When Pydantic validation fails for any field.
        """
        # First pass - validate without metadata so we can read the resolved
        # environment value before constructing ConfigurationMetadata.
        try:
            partial = KernelConfig(**values)
        except ValidationError as exc:
            raise _format_error(exc) from exc

        # Construct provenance metadata using the resolved environment.
        metadata = ConfigLoader.build_metadata(
            sources=sources,
            environment=partial.environment,
        )

        # Second pass - inject metadata into a new frozen instance.
        # model_copy is the Pydantic v2 idiomatic way to derive a new frozen model.
        try:
            config = partial.model_copy(update={"metadata": metadata})
        except ValidationError as exc:  # pragma: no cover
            raise _format_error(exc) from exc

        return config

    def validate_config(self, config: KernelConfig) -> bool:
        """
        Perform a semantic post-load sanity check on an already-validated
        :class:`KernelConfig`.

        Returns ``True`` when the configuration is consistent.

        Raises
        ------
        InvalidConfigurationException
            When semantic constraints are violated (e.g. ``debug=True`` in
            production).
        """
        if config.environment == Environment.PRODUCTION and config.debug:
            raise InvalidConfigurationException(
                "debug",
                "debug mode must not be enabled in production.",
            )
        return True


# ---------------------------------------------------------------------------
# Private helpers
# ---------------------------------------------------------------------------


def _format_error(exc: ValidationError) -> InvalidConfigurationException:
    """Convert a Pydantic :class:`~pydantic.ValidationError` to a friendly exception."""
    errors = exc.errors(include_url=False)
    if errors:
        first = errors[0]
        field = ".".join(str(loc) for loc in first.get("loc", ("unknown",)))
        reason = first.get("msg", "validation failed")
        return InvalidConfigurationException(field, reason)
    return InvalidConfigurationException("unknown", str(exc))
