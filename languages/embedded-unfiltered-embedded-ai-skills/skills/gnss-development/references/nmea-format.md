# NMEA capture format

Supply one standard printable ASCII `$ttsss,...*HH` sentence per line. The tool allows at most 80 data characters before the line ending and checks the XOR of bytes between the dollar sign and asterisk. GGA is classified by its single-digit quality field; RMC is classified by its A/V status. Other standard-shaped sentences are only checksum-validated. Match the receiver's documentation for quality codes and sentence fields.

Run `scripts/nmea-log.py /path/receiver.nmea --json --verbose` to include bounded detail for valid as well as invalid lines. Evidence identifies the 1-based source line and sentence header. Coordinates stay in the input file. A valid checksum attests to the captured sentence contents under this checksum, not to fix quality, satellite visibility, correct UTC, or an RF diagnosis. Proprietary, binary, tagged and longer vendor extensions require their own receiver-specific parser.
