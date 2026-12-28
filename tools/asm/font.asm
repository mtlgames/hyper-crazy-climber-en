; Replace the BIOS lookup in place. The existing expanders read 15 little-endian
; halfwords, MSB first within each byte. Keep the BIOS path for fullwidth pairs.
.psx
.open "SLPS_002.48", 0x8000F800
.org 0x800B116C
.area 0x84, 0
    lb    t0, 0(a0)
    lbu   t1, 1(a0)
    bltz  t0, bios
    sll   t2, t0, 3
    addu  t0, t0, t2
    sll   t2, t1, 3
    addu  t1, t1, t2
    lui   v0, 0x800B
    addiu t2, v0, 0x1700       ; font - 32 * 9
    addu  t0, t0, t2
    addu  t1, t1, t2
    addiu v0, v0, 0x1B78       ; aligned scratch, initially blank
    addiu t2, v0, 4
    ori   t3, zero, 0xEEE      ; advance source after rows 1,2,3 of each four
row:
    lbu   t4, 0(t0)
    lbu   t5, 0(t1)
    andi  t6, t3, 1
    sb    t4, 0(t2)
    sb    t5, 1(t2)
    addu  t0, t0, t6
    addu  t1, t1, t6
    srl   t3, t3, 1
    bnez  t3, row
    addiu t2, t2, 2
    jr    ra
    nop
bios:
    andi  a0, t0, 0xFF
    sll   a0, a0, 8
    j     0x800B5930
    or    a0, a0, t1
.endarea

.org 0x800B1820
.area 0x380, 0
    .incbin "font.bin"
.endarea
.close
