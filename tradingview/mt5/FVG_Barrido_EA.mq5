//+------------------------------------------------------------------+
//|  FVG_Barrido_EA.mq5                                              |
//|  Barrido del día anterior + ruptura + FVG de la ruptura +        |
//|  orden límite en el 50% del FVG (reglas medidas en fxsatan.py).  |
//|                                                                  |
//|  Venta (compra en espejo), en velas de H1 CERRADAS:              |
//|  1. Una vela barre el máximo del día anterior (PDH).             |
//|  2. Ruptura: cierre debajo del último mínimo pivote (2 velas a   |
//|     cada lado) confirmado antes del barrido, en <= 24 velas.     |
//|  3. FVG bajista del tramo H→ruptura más cercano a la ruptura,    |
//|     con su 50% en la mitad superior del tramo (premium).         |
//|  4. SELL LIMIT en el 50% del FVG, vence en 12 h. SL = máximo     |
//|     barrido. TP = mínimo del día anterior. Solo si R:R >= 2.     |
//|  Un setup por dirección y por día. Riesgo fijo en % del balance. |
//|  Frenos: pérdida diaria y pérdida total (cierra todo y se para). |
//|  Usar en un gráfico H1 por símbolo. PROBAR PRIMERO EN DEMO.      |
//+------------------------------------------------------------------+
#property copyright "CRT Ritmo / estudio propio"
#property version   "1.00"

#include <Trade/Trade.mqh>
CTrade trade;

input double RiesgoPct      = 0.50;   // Riesgo por operación (% del balance)
input double RRMin          = 2.0;    // R:R mínimo hasta el objetivo
input int    ValidezHoras   = 12;     // Validez de la orden límite (horas)
input int    MaxVelasRuptura= 24;     // Velas máximas entre barrido y ruptura
input bool   SoloLondresNY  = false;  // Solo rupturas 02-12 h de Nueva York
input int    DesfaseNY      = 7;      // Horas que el servidor va adelante de Nueva York (FundedNext suele ser +7)
input double FrenoDiarioPct = 4.0;    // Freno: pérdida del día (% del balance al inicio del día) -> cierra todo
input double FrenoTotalPct  = 9.0;    // Freno: pérdida total (% del balance inicial) -> se detiene
input double BalanceCuenta  = 0;      // Balance inicial de la prueba (ej. 25000). 0 = el balance al iniciar el EA
input long   Magic          = 26120401;

// Estado por dirección: 0 nada · 1 barrido, esperando ruptura · 2 hecho hoy
struct Estado { int st; double H; double L; datetime tH; datetime tSw; double piv; };
Estado V, C;
datetime ultimaVela = 0, diaActual = 0;
double   balanceDia = 0, balanceInicial = 0;
bool     detenido = false;

//+------------------------------------------------------------------+
int OnInit()
{
   if(_Period != PERIOD_H1) { Print("Usar en un gráfico de H1"); return(INIT_PARAMETERS_INCORRECT); }
   trade.SetExpertMagicNumber(Magic);
   balanceInicial = BalanceCuenta > 0 ? BalanceCuenta : AccountInfoDouble(ACCOUNT_BALANCE);
   ResetEstado(V); ResetEstado(C);
   return(INIT_SUCCEEDED);
}

void ResetEstado(Estado &e) { e.st = 0; e.H = 0; e.L = 0; e.tH = 0; e.tSw = 0; e.piv = 0; }

//+------------------------------------------------------------------+
// Último mínimo (d=-1) o máximo (d=1) pivote confirmado antes de la vela 'desde' (índice de serie)
double Pivote(int d, int desde)
{
   for(int i = desde + 3; i <= desde + 25; i++)      // sus 2 velas de la derecha cierran antes de la vela del barrido
   {
      double x = (d == -1) ? iLow(_Symbol, PERIOD_H1, i) : iHigh(_Symbol, PERIOD_H1, i);
      bool ok = true;
      for(int j = i - 2; j <= i + 2 && ok; j++)
      {
         if(j == i) continue;
         double y = (d == -1) ? iLow(_Symbol, PERIOD_H1, j) : iHigh(_Symbol, PERIOD_H1, j);
         if((d == -1 && y <= x) || (d == 1 && y >= x)) ok = false;
      }
      if(ok) return x;
   }
   return 0;
}

//+------------------------------------------------------------------+
double Lotes(double ent, double sl)
{
   double riesgo = AccountInfoDouble(ACCOUNT_BALANCE) * RiesgoPct / 100.0;
   double tv = SymbolInfoDouble(_Symbol, SYMBOL_TRADE_TICK_VALUE_LOSS);
   double ts = SymbolInfoDouble(_Symbol, SYMBOL_TRADE_TICK_SIZE);
   if(tv <= 0 || ts <= 0) return 0;
   double perdidaLote = MathAbs(ent - sl) / ts * tv;
   if(perdidaLote <= 0) return 0;
   double paso = SymbolInfoDouble(_Symbol, SYMBOL_VOLUME_STEP);
   double lot = MathFloor(riesgo / perdidaLote / paso) * paso;
   lot = MathMin(lot, SymbolInfoDouble(_Symbol, SYMBOL_VOLUME_MAX));
   if(lot < SymbolInfoDouble(_Symbol, SYMBOL_VOLUME_MIN)) return 0;   // el stop es demasiado grande para el riesgo
   return lot;
}

//+------------------------------------------------------------------+
void CerrarTodo()
{
   for(int i = PositionsTotal() - 1; i >= 0; i--)
   {
      ulong t = PositionGetTicket(i);
      if(PositionGetInteger(POSITION_MAGIC) == Magic && PositionGetString(POSITION_SYMBOL) == _Symbol) trade.PositionClose(t);
   }
   for(int i = OrdersTotal() - 1; i >= 0; i--)
   {
      ulong t = OrderGetTicket(i);
      if(OrderGetInteger(ORDER_MAGIC) == Magic && OrderGetString(ORDER_SYMBOL) == _Symbol) trade.OrderDelete(t);
   }
}

// Cancela órdenes pendientes vencidas (12 h) o cuyo objetivo ya se tocó sin llenarse
void LimpiarPendientes()
{
   for(int i = OrdersTotal() - 1; i >= 0; i--)
   {
      ulong t = OrderGetTicket(i);
      if(OrderGetInteger(ORDER_MAGIC) != Magic || OrderGetString(ORDER_SYMBOL) != _Symbol) continue;
      double tp = OrderGetDouble(ORDER_TP);
      long tipo = OrderGetInteger(ORDER_TYPE);
      double h = iHigh(_Symbol, PERIOD_H1, 1), l = iLow(_Symbol, PERIOD_H1, 1);
      bool vencida = (datetime)OrderGetInteger(ORDER_TIME_SETUP) + ValidezHoras * 3600 <= TimeCurrent();
      if(vencida || (tipo == ORDER_TYPE_SELL_LIMIT && l <= tp) || (tipo == ORDER_TYPE_BUY_LIMIT && h >= tp)) trade.OrderDelete(t);
   }
}

//+------------------------------------------------------------------+
void Procesar(int d, Estado &e)
{
   double pd   = (d == -1) ? iHigh(_Symbol, PERIOD_D1, 1) : iLow(_Symbol, PERIOD_D1, 1);   // nivel barrido
   double obj  = (d == -1) ? iLow(_Symbol, PERIOD_D1, 1) : iHigh(_Symbol, PERIOD_D1, 1);   // objetivo
   double h1 = iHigh(_Symbol, PERIOD_H1, 1), l1 = iLow(_Symbol, PERIOD_H1, 1), c1 = iClose(_Symbol, PERIOD_H1, 1);
   datetime t1 = iTime(_Symbol, PERIOD_H1, 1);
   if(pd <= 0) return;

   if(e.st == 0)
   {
      if((d == -1 && h1 > pd) || (d == 1 && l1 < pd))
      {
         e.st = 1; e.tSw = t1; e.tH = t1;
         e.H = (d == -1) ? h1 : l1;
         e.L = (d == -1) ? l1 : h1;
         e.piv = Pivote(d, 1);                       // pivote confirmado antes de la vela del barrido
         if(e.piv == 0) e.st = 2;
      }
      return;
   }
   if(e.st != 1) return;

   if((d == -1 && h1 > e.H) || (d == 1 && l1 < e.H)) { e.H = (d == -1) ? h1 : l1; e.L = (d == -1) ? l1 : h1; e.tH = t1; }
   else e.L = (d == -1) ? MathMin(e.L, l1) : MathMax(e.L, h1);

   int velas = iBarShift(_Symbol, PERIOD_H1, e.tSw) - 1;
   if(velas > MaxVelasRuptura) { e.st = 2; return; }
   if(!((d == -1 && c1 < e.piv) || (d == 1 && c1 > e.piv))) return;

   e.st = 2;                                         // hubo ruptura: se evalúa una sola vez
   int hasta = iBarShift(_Symbol, PERIOD_H1, e.tH) - 2;
   double top = 0, bot = 0;
   for(int k = 1; k <= MathMin(hasta, 60); k++)      // k = vela 3 del FVG (índice de serie), desde la ruptura hacia atrás
   {
      double a_l = iLow(_Symbol, PERIOD_H1, k + 2), a_h = iHigh(_Symbol, PERIOD_H1, k + 2);
      double c_l = iLow(_Symbol, PERIOD_H1, k),     c_h = iHigh(_Symbol, PERIOD_H1, k);
      if(d == -1 && a_l > c_h) { top = a_l; bot = c_h; break; }
      if(d == 1  && a_h < c_l) { top = c_l; bot = a_h; break; }
   }
   if(top == 0) return;
   if(SoloLondresNY)
   {
      MqlDateTime mt; TimeToStruct(t1 - DesfaseNY * 3600, mt);
      if(mt.hour < 2 || mt.hour >= 12) return;
   }
   double ce = (top + bot) / 2.0;
   double mitad = (e.H + e.L) / 2.0;
   if((d == -1 && ce < mitad) || (d == 1 && ce > mitad)) return;          // premium / discount
   double ries = MathAbs(e.H - ce);
   if(ries <= 0 || (d == -1 && obj >= ce) || (d == 1 && obj <= ce)) return;
   if(MathAbs(ce - obj) / ries < RRMin) return;

   int dig = (int)SymbolInfoInteger(_Symbol, SYMBOL_DIGITS);
   ce = NormalizeDouble(ce, dig); double sl = NormalizeDouble(e.H, dig), tp = NormalizeDouble(obj, dig);
   double lot = Lotes(ce, sl);
   if(lot <= 0) { Print("Setup sin lote válido (stop grande para el riesgo)"); return; }
   double bid = SymbolInfoDouble(_Symbol, SYMBOL_BID), ask = SymbolInfoDouble(_Symbol, SYMBOL_ASK);
   bool ok = false;
   if(d == -1 && ce > bid) ok = trade.SellLimit(lot, ce, _Symbol, sl, tp, ORDER_TIME_GTC, 0, "FVG Barrido V");
   if(d == 1  && ce < ask) ok = trade.BuyLimit(lot, ce, _Symbol, sl, tp, ORDER_TIME_GTC, 0, "FVG Barrido C");
   PrintFormat("Setup %s · límite %.5f · SL %.5f · TP %.5f · 1:%.1f · lote %.2f · %s", d == -1 ? "VENTA" : "COMPRA", ce, sl, tp, MathAbs(ce - obj) / ries, lot, ok ? "orden enviada" : "no enviada (precio ya pasó el nivel)");
}

//+------------------------------------------------------------------+
void OnTick()
{
   // Frenos de riesgo (cada tick)
   double eq = AccountInfoDouble(ACCOUNT_EQUITY);
   MqlDateTime hoy; TimeToStruct(TimeCurrent(), hoy);
   datetime dia = StringToTime(StringFormat("%04d.%02d.%02d", hoy.year, hoy.mon, hoy.day));
   if(dia != diaActual)
   {
      diaActual = dia; balanceDia = AccountInfoDouble(ACCOUNT_BALANCE);
      ResetEstado(V); ResetEstado(C);                 // un setup por dirección y por día
   }
   if(!detenido && eq <= balanceInicial * (1.0 - FrenoTotalPct / 100.0)) { CerrarTodo(); detenido = true; Print("FRENO TOTAL: EA detenido"); }
   if(detenido) return;
   if(eq <= balanceDia * (1.0 - FrenoDiarioPct / 100.0))
   {
      CerrarTodo(); V.st = 2; C.st = 2;               // nada más por hoy
      return;
   }

   // Lógica solo al cerrar cada vela de H1
   datetime t0 = iTime(_Symbol, PERIOD_H1, 0);
   if(t0 == ultimaVela) return;
   ultimaVela = t0;
   LimpiarPendientes();
   Procesar(-1, V);
   Procesar(1, C);
}
//+------------------------------------------------------------------+
