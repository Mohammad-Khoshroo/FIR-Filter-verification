from cocotb.triggers import RisingEdge, Timer
from cocotb.utils import get_sim_time

from utils import to_signed_16, to_unsigned_16


class MemoryModels:
    def __init__(self, raw_inputs: list[int], size: int = 16):
        if len(raw_inputs) != size:
            raise ValueError(f"Expected {size} input samples, got {len(raw_inputs)}")
        self.size = size
        self.in_mem: list[int] = [to_signed_16(v) for v in raw_inputs]
        self.out_mem: list[int | None] = [None] * size
        self.transactions: list[dict] = []

    async def run(self, dut) -> None:
        """
        Service memory requests each clock cycle after combinational settle:
        - When readMem == 1: drive xBus with in_mem[xAddress]
        - When writeMem == 1: capture Result into out_mem[yAddress]
        """
        cycle = 0
        while True:
            await RisingEdge(dut.clk)
            await Timer(1, unit="ns")
            cycle += 1
            time_ns = float(get_sim_time(unit="ns"))

            if int(dut.readMem.value) == 1:
                x_addr = dut.xAddress.value.to_unsigned()
                sample = self.in_mem[x_addr]
                dut.xBus.value = to_unsigned_16(sample)
                self.transactions.append(
                    {
                        "cycle": cycle,
                        "time_ns": time_ns,
                        "op": "READ",
                        "addr": x_addr,
                        "value": sample,
                    }
                )
                dut._log.info(
                    f"[Cycle {cycle:3d} | {time_ns:6.1f} ns] READ  xAddress={x_addr:2d} -> xBus={sample}"
                )

            if int(dut.writeMem.value) == 1:
                y_addr = dut.yAddress.value.to_unsigned()
                result = dut.Result.value.to_signed()
                self.out_mem[y_addr] = result
                self.transactions.append(
                    {
                        "cycle": cycle,
                        "time_ns": time_ns,
                        "op": "WRITE",
                        "addr": y_addr,
                        "value": result,
                    }
                )
                dut._log.info(
                    f"[Cycle {cycle:3d} | {time_ns:6.1f} ns] WRITE yAddress={y_addr:2d} <- Result={result}"
                )
