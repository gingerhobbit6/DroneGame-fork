"""Official protobuf conversion and bounded SAPIENT TCP framing."""

import asyncio
import re
import struct
from collections.abc import Mapping

from google.protobuf.descriptor import FieldDescriptor
from google.protobuf.json_format import MessageToDict, ParseDict, ParseError
from google.protobuf.message import DecodeError, Message
from google.protobuf.timestamp_pb2 import Timestamp

from sapient_msg.bsi_flex_335_v2_0.registration_pb2 import Registration
from sapient_msg.bsi_flex_335_v2_0.sapient_message_pb2 import SapientMessage
from sapient_msg.proto_options_pb2 import ValidationOptions, field_options, oneof_options

MAX_FRAME_BYTES = 1024 * 1024
# Every is_uuid annotation in this schema identifies a node (BSI Flex 335 v2.0, 6.2.4).
NODE_UUID_V4 = re.compile(r"[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}", re.ASCII | re.I)
ULID = re.compile(r"[0-7][0-9A-HJKMNP-TV-Z]{25}", re.ASCII | re.I)
# Table 15 also identifies this unannotated repeated string as a list of node UUIDs.
DEPENDENT_NODES = Registration.DESCRIPTOR.fields_by_name["dependent_nodes"]


class InvalidSapientMessage(ValueError):
    """A message cannot be used at the SAPIENT boundary."""


def _present(message: Message, field: FieldDescriptor) -> bool:
    value = getattr(message, field.name)
    if field.is_repeated:
        return len(value) > 0
    if field.has_presence:
        return message.HasField(field.name)
    return value != field.default_value


def _validate_value(value, field: FieldDescriptor, rules: ValidationOptions, path: str) -> None:
    if (rules.is_uuid or field == DEPENDENT_NODES) and not NODE_UUID_V4.fullmatch(value):
        raise InvalidSapientMessage(f"{path} must be a UUID v4")
    if rules.is_ulid and not ULID.fullmatch(value):
        raise InvalidSapientMessage(f"{path} must be a ULID")
    if field.enum_type is not None:
        if value not in field.enum_type.values_by_number:
            raise InvalidSapientMessage(f"{path} has unknown enum value {value}")
        if rules.is_mandatory and value == 0:
            raise InvalidSapientMessage(f"{path} cannot be UNSPECIFIED")
    elif field.message_type is not None:
        _validate_fields(value, path)


def _validate_fields(message: Message, prefix: str) -> None:
    if isinstance(message, Timestamp):
        # Binary protobuf accepts seconds/nanos outside the well-known Timestamp range.
        try:
            message.ToNanoseconds()
        except ValueError as error:
            raise InvalidSapientMessage(f"{prefix} is outside the protobuf Timestamp range") from error
        return

    descriptor = message.DESCRIPTOR
    for oneof in descriptor.oneofs:
        options = oneof.GetOptions()
        if options.HasExtension(oneof_options) and options.Extensions[oneof_options].is_mandatory:
            if message.WhichOneof(oneof.name) is None:
                raise InvalidSapientMessage(f"{prefix}.{oneof.name} is mandatory")

    for field in descriptor.fields:
        rules = field.GetOptions().Extensions[field_options]
        present = _present(message, field)
        path = f"{prefix}.{field.name}"
        if rules.is_mandatory and not present:
            raise InvalidSapientMessage(f"{path} is mandatory")
        if not present:
            continue
        value = getattr(message, field.name)
        if field.is_repeated:
            for index, item in enumerate(value):
                _validate_value(item, field, rules, f"{path}[{index}]")
        else:
            _validate_value(value, field, rules, path)


def validate_message(message: SapientMessage) -> None:
    """Check Dstl's annotations, node IDs, timestamps and enumerations against v2.0."""
    if not isinstance(message, SapientMessage):
        raise TypeError("expected an official SapientMessage")
    _validate_fields(message, "SapientMessage")
    # Clause 6.2.2 requires a destination for both acceptance and rejection.
    if message.HasField("registration_ack") and not message.HasField("destination_id"):
        raise InvalidSapientMessage("SapientMessage.destination_id is mandatory for registration_ack")


def from_json(data: Mapping[str, object]) -> SapientMessage:
    """Parse proto JSON with unknown-field rejection and Dstl annotations."""
    if not isinstance(data, Mapping):
        raise InvalidSapientMessage("expected a message object")
    try:
        message = ParseDict(dict(data), SapientMessage(), ignore_unknown_fields=False)
        validate_message(message)
    except (ValueError, TypeError, ParseError) as error:
        raise InvalidSapientMessage(str(error)) from error
    return message


def to_json(message: SapientMessage) -> dict[str, object]:
    validate_message(message)
    return MessageToDict(message, preserving_proto_field_name=True)


async def read_frame(reader: asyncio.StreamReader, *, max_size: int = MAX_FRAME_BYTES) -> SapientMessage:
    """Read one length-prefixed binary message without allocating unbounded data."""
    (length,) = struct.unpack("<I", await reader.readexactly(4))
    if length == 0 or length > max_size:
        raise InvalidSapientMessage(f"frame length {length} is outside 1..{max_size}")
    payload = await reader.readexactly(length)
    message = SapientMessage()
    try:
        message.ParseFromString(payload)
        validate_message(message)
    except (DecodeError, ValueError) as error:
        raise InvalidSapientMessage(str(error)) from error
    return message


async def write_frame(writer: asyncio.StreamWriter, message: SapientMessage, *, max_size: int = MAX_FRAME_BYTES) -> None:
    """Write one length-prefixed official protobuf message."""
    validate_message(message)
    payload = message.SerializeToString()
    if not payload or len(payload) > max_size:
        raise InvalidSapientMessage(f"frame length {len(payload)} is outside 1..{max_size}")
    writer.write(struct.pack("<I", len(payload)) + payload)
    await writer.drain()
