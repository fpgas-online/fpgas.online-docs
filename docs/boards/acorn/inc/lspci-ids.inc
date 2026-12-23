The line after the address says which image the card runs:

```text
The factory Sqrl firmware:
  Processing accelerators [1200]: Squirrels Research Labs Acorn CLE-215+ [1e24:021f]
  Processing accelerators [1200]: Squirrels Research Labs Acorn CLE-101 [1e24:0101]
The vendor (RHS Research) XDMA sample image:
  Processing accelerators [1200]: Xilinx Corporation 7-Series FPGA Hard PCIe block (AXI/debug) [10ee:7011]
The fpgas.online Acorn design (built with Vivado's PCIe IP):
  Memory controller [0580]: Xilinx Corporation Device [10ee:7021]
```

test-designs' open-source PCIe test build is not in this list. Its `pcie_7x` core gives `10ee:7011` with class `0580`, so its line names the XDMA sample's device. None has been read on a card.
