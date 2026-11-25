"""第11讲电源数值/状态核对：标准库，目标 < 2秒。

对应 ../11_供电、稳压、电池与功耗预算.md 第1—8节及作业。
输入、负载、容差、效率与限值全为教学假设，不是具体芯片或电池保证。
Buck/Boost用分段电感电压与独立中点积分交叉核功率；保持用时间积分核能量解。
--audit只读核本讲、图形引用、导览/AA/PLAN，不写日志、不重生成旧图。
"""
from __future__ import annotations

import argparse
import math
import re
import time
from itertools import product
from pathlib import Path

COURSE=Path(__file__).resolve().parents[1]
LECTURE=COURSE/"11_供电、稳压、电池与功耗预算.md"
COUNT=0


def check(condition:bool,label:str)->None:
    global COUNT
    COUNT+=1
    if not condition:
        raise AssertionError(label)


def near(value:float,expected:float,label:str,tol:float=1e-9)->None:
    check(math.isclose(value,expected,rel_tol=tol,abs_tol=tol),label)


def loads():
    print("EXP1 output rail: average, peak and static path drop")
    avg=.9*.020+.1*.200+.008
    peak=.200+.008
    near(avg,.046,"time weighted current")
    near(peak,.208,"coincident peak")
    sampled=[.028]*90+[.208]*10
    near(sum(sampled)/len(sampled),avg,"independent state timeline")
    near(3.3-avg*1.5,3.231,"average current static voltage")
    near(3.3-peak*1.5,2.988,"peak current static voltage")
    check(3.3-peak*1.5<3.0,"peak misses assumed voltage floor")
    print(f"  Iavg={avg*1000:.6f}mA Ipeak={peak*1000:.6f}mA Pnom_avg={3.3*avg:.6f}W Pnom_peak={3.3*peak:.6f}W")
    print("  Vs3.3V Rpath1.5ohm -> Vavg_model3.231V Vpeak_model2.988V < assumed3.0V")


def ldo():
    print("EXP2 LDO: fixed control current, loss, heat and light load")
    for vin,expected in [(5,.345),(12,1.752)]:
        pin=vin*(.200+.001);pout=3.3*.200
        loss=pin-pout
        near(loss,expected,"LDO power conservation")
        near(loss,(vin-3.3)*.200+vin*.001,"independent LDO loss decomposition")
        print(f"  Vin={vin:g}V -> Pin={pin:.6f}W Pout={pout:.6f}W Ploss={loss:.6f}W efficiency={pout/pin*100:.6f}%")
    near(40+1.752*50,127.6,"steady junction temperature")
    check(127.6>125,"nominal thermal fail under assumed installation")
    temps=[]
    for vin,current,control,theta,ambient in product([10.8,13.2],[.18,.22],[.0005,.0015],[40,60],[25,50]):
        loss=(vin-3.3)*current+vin*control
        temp=ambient+loss*theta
        temps.append(temp)
        check(loss>0,"LDO corner physical heat sign")
    check(min(temps)<125<max(temps),"installation/input/load corners straddle thermal limit")
    print(f"  Ta40C theta50C/W -> Tj127.6C > assumed125C; chosen corner Tj range={min(temps):.6f}..{max(temps):.6f}C")
    for control in [.001,5e-6]:
        eta=3.3*10e-6/(3.7*(10e-6+control))
        check(0<eta<1,"light load efficiency valid")
        print(f"  Vin3.7V Vout3.3V Iout10uA control={control*1e6:g}uA -> eta={eta*100:.6f}%")


def dropout():
    print("EXP3 minimum actual regulator input, not battery label")
    actual=3.6-(.200+.001)*.5
    needed=3.3+.25
    near(actual,3.4995,"regulator input node")
    near(actual-needed,-.0505,"headroom")
    check(actual<needed,"lack of dropout guarantee")
    for path in [.1,.5,1.0]:
        value=3.6-.201*path
        check(value<=3.6,"path cannot create input headroom")
        print(f"  source3.6V Iin201mA Rpath={path:g}ohm -> Vin={value:.6f}V, headroom={value-needed:.6f}V")


def cycle_power(vin:float,vout:float,inductance:float,frequency:float,load:float,kind:str):
    duty=vout/vin if kind=="buck" else 1-vin/vout
    period=1/frequency
    on=duty*period;off=period-on
    rise=(vin-vout)*on/inductance if kind=="buck" else vin*on/inductance
    mean=load if kind=="buck" else vout*load/vin
    low=mean-rise/2;high=mean+rise/2
    slope_on=(vin-vout)/inductance if kind=="buck" else vin/inductance
    slope_off=-vout/inductance if kind=="buck" else (vin-vout)/inductance
    near(low+slope_on*on,high,"on interval current increase")
    near(high+slope_off*off,low,"off interval current returns")
    check(low>0,"stated CCM requires positive minimum")
    # 在开/关各段独立中点积分，电流是时间线性，避免跨切换点抽样歧义。
    input_charge=output_charge=0.0
    for duration,start,slope,enabled in [(on,low,slope_on,True),(off,high,slope_off,False)]:
        dt=duration/1000
        for index in range(1000):
            current=start+slope*(index+.5)*dt
            input_current=current if kind=="boost" or enabled else 0.0
            output_current=current if kind=="buck" or not enabled else 0.0
            input_charge+=input_current*dt
            output_charge+=output_current*dt
    input_avg=input_charge/period;output_avg=output_charge/period
    near(output_avg,load,"independent output charge balance")
    near(vin*input_avg,vout*load,"independent ideal cycle input/output energy")
    return duty,on,rise,low,high,input_avg


def buck():
    print("EXP4 ideal buck cycle and real-point efficiency are separate models")
    duty,on,ripple,low,high,input_avg=cycle_power(12,3.3,47e-6,500e3,.200,"buck")
    near(duty,.275,"buck duty")
    near(ripple,.101808510638,"buck ripple")
    check(.020-ripple/2<0,"20mA invalidates same diode-CCM triangle")
    print(f"  D={duty:.6f} ton={on*1e6:.6f}us dIL={ripple*1000:.6f}mA Imin={low*1000:.6f}mA Imax={high*1000:.6f}mA")
    print(f"  independent cycle mean input={input_avg*1000:.6f}mA; output200mA; ideal power0.66W")
    pin=.66/.9
    near(pin,.733333333333,"90percent point input power")
    print(f"  efficiency90% assumed -> Pin={pin:.9f}W Iin={pin/12*1000:.6f}mA Ploss={pin-.66:.9f}W")


def boost():
    print("EXP5 ideal boost paths and low-input source burden")
    duty,on,ripple,low,high,input_avg=cycle_power(3,5,22e-6,500e3,.200,"boost")
    near(duty,.4,"boost duty")
    near(input_avg,1/3,"boost mean source current")
    near(high,.387878787879,"boost peak")
    print(f"  D={duty:.6f} ton={on*1e6:.6f}us dIL={ripple*1000:.6f}mA Iavg={input_avg*1000:.6f}mA Imax={high*1000:.6f}mA")
    for vin,eta in [(3,.90),(2.8,.85),(2.5,.80)]:
        current=1/(vin*eta)
        check(current>.200,"boost source current exceeds output at these points")
        print(f"  Pout1W Vin={vin:g}V eta={eta:.2f} -> Pin={1/eta:.9f}W Iin={current*1000:.6f}mA")
    near(1/(2.8*.85),.420168067227,"low voltage source current")


def transient():
    print("EXP6 cap provides current deficit only; fixed50us segment")
    deficit,duration,esr=.180,50e-6,.1
    for cap in [100e-6,20e-6]:
        storage=deficit*duration/cap
        total=storage+deficit*esr
        for pieces in [100,1000,5000]:
            voltage=3.3
            dt=duration/pieces
            for _ in range(pieces):
                voltage-=deficit*dt/cap
            near(voltage,3.3-storage,"independent capacitor integration",tol=1e-8)
        print(f"  Ceff={cap*1e6:g}uF dVc={storage:.6f}V ESRstep={deficit*esr:.6f}V -> Vterminal={3.3-total:.6f}V")
    check(3.3-.18*50e-6/100e-6-.018>3.0,"100uF fixed-segment voltage passes")
    check(3.3-.18*50e-6/20e-6-.018<3.0,"20uF fixed-segment voltage fails")
    worst=0.0
    for cap,resistance,duration in product([80e-6,120e-6],[.05,.15],[40e-6,50e-6]):
        drop=.18*duration/cap+.18*resistance
        worst=max(worst,drop)
        check(drop<.3,"selected simple capacitor corners stay above3V")
    print(f"  chosen C80..120uF ESR0.05..0.15ohm gap40..50us -> worst_drop={worst:.6f}V (no loop recovery modeled)")


def inrush_hold():
    print("EXP7 startup current and constant-power energy hold")
    cap=.001
    near(cap*5/.010,.5,"controlled ramp capacitor current")
    near(5/.2,25,"uncontrolled RC initial scale")
    energy=.5*cap*(5**2-3.6**2)
    hold=energy*.9/.5
    near(energy,.00602,"usable capacitor energy")
    near(hold,.010836,"hold time")
    print(f"  1000uF to5V in10ms -> Icap0.5A; uncontrolled0.2ohm initial25A scale only")
    print(f"  start5V stop3.6V Pout0.5W eta0.9 -> usable_input={energy:.8f}J hold={hold*1000:.6f}ms")
    errors=[]
    for pieces in [100,1000,5000]:
        voltage=5.0
        dt=hold/pieces
        for _ in range(pieces):
            voltage-=.5/(.9*cap*voltage)*dt
        error=abs(voltage-3.6)
        errors.append(error)
        print(f"  Euler pieces={pieces} end_voltage={voltage:.9f}V error_to3.6V={error:.9f}V")
    check(errors[2]<errors[1]<errors[0],"hold ODE convergence")
    for power in [.25,.5,1.0]:
        near(energy*.9/power*power,energy*.9,"hold output energy")


def battery():
    print("EXP8 Ah vs Wh, usable energy and capacity conditions")
    near(2*3600,7200,"2Ah in coulombs")
    energy=3.7*2
    near(energy,7.4,"nominal energy approximation")
    # 假想随电荷释放的电压4.2..3.2V，中点独立累计，平均3.7V，仅核单位关系。
    integrated=sum((4.2-(index+.5)/1000)*2/1000 for index in range(1000))
    near(integrated,energy,"piecewise energy integration")
    for usable,eta in [(.6,.8),(.8,.9),(.9,.95)]:
        delivered=energy*usable*eta
        runtime=delivered/.5
        check(0<delivered<energy,"usable and conversion coefficients")
        print(f"  E7.4Wh usable={usable:.2f} eta={eta:.2f} -> delivered={delivered:.6f}Wh runtime_at0.5W={runtime:.6f}h")
    near(energy*.8*.9/.5,10.656,"battery runtime model")
    for volts,ah in [(7.4,2),(3.7,4)]:
        near(volts*ah,14.8,"two matched ideal cells energy")
    for rate,current in [(.5,1),(1,2),(2,4)]:
        near(rate*2,current,"C-rate is not allowed-current guarantee")
    print("  two matched3.7V/2Ah: series7.4V/2Ah; parallel3.7V/4Ah; both14.8Wh (no pack building)")


def charging():
    print("EXP9 charging and system power share one source budget")
    near(1/.5,2,"constant0.5A needs2h for1Ah by charge only")
    near((5-3)*.5,1,"linear charge-path heat scale")
    print("  fixed0.5A to replace1Ah ->2h charge-only; linear5V->3V at0.5A ->1W path heat")
    for load in [1.0,2.2,3.0]:
        source_max=5*.5
        system_input=load/.9
        remaining=source_max-system_input
        possible=remaining>=0
        charge=max(0,remaining)*.85/4
        print(f"  system_out={load:g}W input_need={system_input:.9f}W remaining={remaining:.9f}W max_charge={charge*1000:.6f}mA feasible={possible}")
        if possible:
            near(system_input+charge*4/.85,source_max,"shared-source power budget")
        else:
            check(system_input>source_max,"system alone exceeds source")
    near((2.5-1/.9)*.85/4,.295138888889,"charge at1W system")
    near((2.5-2.2/.9)*.85/4,.011805555556,"charge at2.2W system")
    check(.020+.100>.050,"total-node current cannot satisfy assumed termination")
    print("  battery20mA + system100mA -> total120mA > assumed50mA termination criterion")


def multirail_ripple():
    print("EXP10 multiple rails, source contention and independent ripple criteria")
    pin=.66/.9+.5/.85+12*.002
    near(pin,1.345568627451,"multirail input sum")
    near(1/.8,1.25,"second stage required input")
    near(1/.8/.9,1.388888888889,"cascade source input")
    near(1/(1/.8/.9),.72,"cascade efficiencies multiply")
    print("  two stages eta0.9 and0.8,1W output -> source1.388888889W, total_eta72%")
    print(f"  3.3V/200mA eta0.9,5V/100mA eta0.85, input12V/2mA -> Pin={pin:.9f}W Iin={pin/12*1000:.6f}mA")
    near((5.10-5.00)/.1,1,"two opposed regulator scale")
    print("  direct5.10V and5.00V sources total0.1ohm ->1A contention scale, not permitted test")
    ripple=(12-3.3)*(.275/500e3)/47e-6
    dv=ripple/(8*500e3*22e-6)
    esr=ripple*.05
    # 正三角电容电流半周期中点积分，分两段而非一条直线近似。
    period=1/500e3
    charge=0.0
    for start,slope in [(0,ripple/2/(period/4)),(ripple/2,-ripple/2/(period/4))]:
        duration=period/4;dt=duration/1000
        charge+=sum((start+slope*(i+.5)*dt)*dt for i in range(1000))
    near(charge/22e-6,dv,"independent positive ripple charge area")
    print(f"  triangle ripple dIL={ripple*1000:.6f}mA -> cap_pp={dv*1000:.6f}mV ESR_pp={esr*1000:.6f}mV conservative_sum={(dv+esr)*1000:.6f}mV")
    near(.020/(10**(40/20)),.0002,"PSRR small signal amplitude")
    print("  PSRR40dB at stated point -> input20mV/output0.2mV; not load-step guarantee")


def audit():
    text=LECTURE.read_text(encoding="utf-8-sig")
    opening=text.split("## 本讲怎么走",1)[0]
    for slot in ["前置","预计时间","一句话定位","本讲回答什么","本讲目标","目标达成","怎么学这一讲","真实验证"]:
        check(slot in opening,"opening slot")
    check(bool(re.search(r"^> \*\*前置",text,re.M)),"opening quotation block")
    headers=list(re.finditer(r"^## (\d+) ",text,re.M))
    check([h.group(1) for h in headers]==[str(i) for i in range(1,11)],"ten ordered sections")
    for index,header in enumerate(headers):
        end=headers[index+1].start() if index+1<len(headers) else text.index("## 本讲小结")
        check(len(re.findall(r"^下一站：",text[header.start():end],re.M))==1,"specific next stop")
    check(len(re.findall(r"^\*\*Q11-\d{2}：",text,re.M))==10,"ten full exercise heads")
    check(text.count("**参考答案：**")==10,"ten flat answers")
    check(len(re.findall(r"^- \[ \]",text,re.M))==5,"five behavior checks")
    for banned in ["“","”","<details>","\\(","\\[","待回填","同上","核账"]:
        check(banned not in text,"format and no deferred explanation")
    check(text.count("```")%2==0 and text.count("$$")%2==0,"paired block delimiters")
    images=re.findall(r"!\[[^\]]*\]\(([^)]+)\)",text)
    check(len(images)==4,"four figures")
    check([re.search(r"fig(\d+)_",p).group(1) for p in images]==["1","2","3","4"],"figure appearance order")
    for image in images:
        check((COURSE/image).is_file(),"figure reference exists")
    for script in set(re.findall(r"scripts/lec11-[\w.-]+\.py",text)):
        check((COURSE/script).is_file(),"script reference exists")
    check("没有实物" in text and "教学假设" in text,"hypothesis and no hardware boundary")
    plan=(COURSE/"PLAN.md").read_text(encoding="utf-8-sig")
    check(bool(re.search(r"^\| 11 \| 供电、稳压、电池与功耗预算 .*\| 已写 \|$",plan,re.M)),"PLAN11done")
    check("状态：11/80" in (COURSE/"00_导览.md").read_text(encoding="utf-8-sig"),"guide status")
    aa=(COURSE/"AA_一览.md").read_text(encoding="utf-8-sig")
    for term in ["LDO","Buck","Boost","电荷容量","电源路径管理","软启动"]:
        check(term in aa,"dictionary supported concept")
    print(f"AUDIT lines={len(text.splitlines())}; figures=4; exercises=10; sections=10")
    print("AUDIT LIMIT: structure does not prove complete natural teaching or physical safety")


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--audit",action="store_true",help="数值后只读核本讲与三文件，不生成图")
    args=parser.parse_args();start=time.perf_counter()
    for experiment in [loads,ldo,dropout,buck,boost,transient,inrush_hold,battery,charging,multirail_ripple]:
        experiment()
    if args.audit:
        audit()
    print(f"[OK] checks={COUNT}; experiments=10; runtime_seconds={time.perf_counter()-start:.4f}")
    print("LIMIT: teaching assumptions, no regulator/battery hardware test, no files overwritten")


if __name__=="__main__":
    main()
