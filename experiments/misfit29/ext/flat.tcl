drc off
gds read reader2_macro.gds
load reader2_macro
select top cell
flatten r2mflat
load r2mflat
select top cell
extract all
ext2spice lvs
ext2spice -o r2mflat.dev.spice
ext2spice cthresh 0
ext2spice rthresh infinite
ext2spice -o r2mflat.pex.spice
quit -noprompt
