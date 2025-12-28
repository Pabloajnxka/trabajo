import React, { useMemo, useState } from 'react';
import { useNavigate } from 'react-router-dom';

import {FiUser, FiUsers, FiMail} from "../assets/icons/vander"

import DatePicker from "react-datepicker";
import "../../node_modules/react-datepicker/dist/react-datepicker.css";

const extraOptions = [
    { id: 'lunch', label: 'Almuerzo parrillada', price: 19990 },
    { id: 'bathrobe', label: 'Bata de baño', price: 8000 },
];

const suggestedDates = [
    { id: 'feb-7', label: 'Vie 7 a Dom 9 Feb', start: new Date(2025, 1, 7), end: new Date(2025, 1, 9) },
    { id: 'feb-14', label: 'Vie 14 a Dom 16 Feb', start: new Date(2025, 1, 14), end: new Date(2025, 1, 16) },
    { id: 'feb-21', label: 'Vie 21 a Dom 23 Feb', start: new Date(2025, 1, 21), end: new Date(2025, 1, 23) },
    { id: 'feb-28', label: 'Vie 28 Feb a Dom 2 Mar', start: new Date(2025, 1, 28), end: new Date(2025, 2, 2) },
];

const parsePrice = (priceStr) => {
    if(!priceStr) return 0;
    const numeric = priceStr.toString().replace(/[^0-9.]/g,'');
    const value = parseFloat(numeric);
    return Number.isNaN(value) ? 0 : value;
}

const USD_RATE = 950; // CLP por USD, ajustar según necesidad

const convertCurrency = (amount, from, to) => {
    if(!amount) return 0;
    if(from === to) return amount;
    if(from === 'USD' && to === 'CLP') return amount * USD_RATE;
    if(from === 'CLP' && to === 'USD') return amount / USD_RATE;
    return amount;
}

const formatPrice = (amount, currency) => {
    const options = {
        style: 'currency',
        currency,
        minimumFractionDigits: currency === 'CLP' ? 0 : 2,
        maximumFractionDigits: currency === 'CLP' ? 0 : 2,
    };
    return amount.toLocaleString(currency === 'CLP' ? 'es-CL' : 'en-US', options);
}

export default function DetailSidebar({mapUrl, priceStr, priceValue, priceCurrency = 'CLP', destination}){
      const [startDate, setStartDate] = useState(new Date());
      const [endDate, setEndDate] = useState(null);
      const [adults, setAdults] = useState(1);
      const [children, setChildren] = useState(0);
      const [selectedExtras, setSelectedExtras] = useState([]);
      const [currency, setCurrency] = useState(priceCurrency || 'CLP');
      const [error, setError] = useState('');
      const navigate = useNavigate();
      const embedUrl = mapUrl || "https://www.google.com/maps/embed?pb=!1m18!1m12!1m3!1d39206.002432144705!2d-95.4973981212445!3d29.709510002925988!2m3!1f0!2f0!3f0!3m2!1i1024!2i768!4f13.1!3m3!1m2!1s0x8640c16de81f3ca5%3A0xf43e0b60ae539ac9!2sGerald+D.+Hines+Waterwall+Park!5e0!3m2!1sen!2sin!4v1566305861440!5m2!1sen!2sin";
      const basePriceRaw = priceValue || parsePrice(priceStr);
      const baseCurrency = priceCurrency || 'CLP';
      const totalPeople = Math.max(0, Number(adults)) + Math.max(0, Number(children));
      const extrasTotal = useMemo(()=>{
        const perPersonExtras = selectedExtras.reduce((acc, id)=>{
            const extra = extraOptions.find((opt)=>opt.id === id);
            return acc + (extra ? extra.price : 0);
        },0);
        return perPersonExtras * totalPeople;
      },[selectedExtras, totalPeople]);
      const baseTotal = convertCurrency(basePriceRaw, baseCurrency, currency) * totalPeople;
      const total = baseTotal + convertCurrency(extrasTotal, 'CLP', currency);
      const deposit = total * 0.5;

      const toggleExtra = (id) => {
        setSelectedExtras((prev)=>{
            if(prev.includes(id)){
                return prev.filter((x)=>x!==id);
            }
            return [...prev, id];
        })
      }

      const handleSubmit = (e) => {
        e.preventDefault();
        if(!totalPeople){
            setError('Ingresa al menos 1 persona.');
            return;
        }
        if(!startDate || !endDate){
            setError('Selecciona el rango completo.');
            return;
        }
        setError('');
        navigate('/cart', {
            state: {
                startDate,
                endDate,
                adults: Number(adults),
                children: Number(children),
                extras: selectedExtras,
                currency,
                total,
                deposit,
                basePrice: basePriceRaw,
                baseCurrency,
                destination,
            }
        });
      }

    return(
        <div className="lg:col-span-4 md:col-span-5">
            <div className="p-4 rounded-md shadow dark:shadow-gray-700 sticky top-20">
                <form onSubmit={handleSubmit}>
                    <div className='flex flex-col'>
                        <label className="font-semibold">Fecha:</label>
                        <div className="flex flex-wrap gap-2 mt-2">
                            {suggestedDates.map((item)=>(
                                <button
                                    type="button"
                                    key={item.id}
                                    onClick={()=>{setStartDate(item.start); setEndDate(item.end);}}
                                    className={`px-3 py-1 rounded-full border text-xs ${startDate?.toDateString() === item.start.toDateString() && endDate?.toDateString() === item.end.toDateString() ? 'bg-red-500 text-white border-red-500' : 'border-gray-200 dark:border-gray-700 text-slate-600 dark:text-slate-300'}`}>
                                    {item.label}
                                </button>
                            ))}
                        </div>
                        <DatePicker
                            selectsRange
                            startDate={startDate}
                            endDate={endDate}
                            onChange={(dates)=>{const [start, end] = dates; setStartDate(start); setEndDate(end);}}
                            className="mt-2 w-full py-2 px-3 h-10 bg-transparent dark:bg-slate-900 dark:text-slate-200 rounded outline-none border border-gray-100 dark:border-gray-800 focus:ring-0 start"
                            placeholderText="Selecciona un rango"
                        />
                    </div>

                    <div className="mt-4">
                        <label className="font-semibold">Moneda:</label>
                        <select value={currency} onChange={(e)=>setCurrency(e.target.value)} className="mt-2 w-full py-2 px-3 h-10 bg-transparent dark:bg-slate-900 dark:text-slate-200 rounded outline-none border border-gray-100 dark:border-gray-800 focus:ring-0">
                            <option value="CLP">CLP</option>
                            <option value="USD">USD</option>
                        </select>
                    </div>

                    <div className="mt-4">
                        <div className="md:flex">
                            <div className="md:w-1/3">
                                <span className="font-medium">Adultos:</span>
                            </div>

                            <div className="md:w-2/3 mt-4 md:mt-0">
                                <div className="form-icon relative">
                                    <FiUser className="w-4 h-4 absolute top-3 start-4"></FiUser>
                                    <input type="number" min="0" value={adults} onChange={(e)=>setAdults(e.target.value)} className="w-full ps-12 py-2 px-3 h-10 bg-transparent dark:bg-slate-900 dark:text-slate-200 rounded outline-none border border-gray-100 dark:border-gray-800 focus:ring-0" placeholder="No. de adultos" id="Noperson" name="number"/>
                                </div>
                            </div>
                        </div>
                        
                        <div className="md:flex mt-4">
                            <div className="md:w-1/3">
                                <span className="font-medium">Niños:</span>
                            </div>

                            <div className="md:w-2/3 mt-4 md:mt-0">
                                <div className="form-icon relative">
                                    <FiUsers className="w-4 h-4 absolute top-3 start-4"></FiUsers>
                                    <input type="number" min="0" value={children} onChange={(e)=>setChildren(e.target.value)} className="w-full ps-12 py-2 px-3 h-10 bg-transparent dark:bg-slate-900 dark:text-slate-200 rounded outline-none border border-gray-100 dark:border-gray-800 focus:ring-0" placeholder="No. de niños" id="Nochildren" name="number"/>
                                </div>
                            </div>
                        </div>
                    </div>

                    <div className="mt-4">
                        <p className="font-medium mb-2">Extras por persona:</p>
                        <div className="space-y-2">
                            {extraOptions.map((opt)=>(
                                <label key={opt.id} className="flex items-center justify-between text-sm">
                                    <div className="flex items-center space-x-2">
                                        <input type="checkbox" checked={selectedExtras.includes(opt.id)} onChange={()=>toggleExtra(opt.id)} />
                                        <span>{opt.label}</span>
                                    </div>
                                    <span className="text-slate-500 dark:text-slate-400">${opt.price.toLocaleString('es-CL')}</span>
                                </label>
                            ))}
                        </div>
                    </div>

                    <div className="mt-4 border-t border-gray-100 dark:border-gray-800 pt-4 space-y-1 text-sm">
                        <div className="flex justify-between">
                            <span>Personas</span>
                            <span>{totalPeople}</span>
                        </div>
                        <div className="flex justify-between">
                            <span>Total extras</span>
                            <span>{formatPrice(convertCurrency(extrasTotal, 'CLP', currency), currency)}</span>
                        </div>
                        <div className="flex justify-between font-semibold">
                            <span>Total</span>
                            <span>{formatPrice(total, currency)}</span>
                        </div>
                        <div className="flex justify-between text-red-500 font-semibold">
                            <span>Anticipo (50%)</span>
                            <span>{formatPrice(deposit, currency)}</span>
                        </div>
                    </div>

                    {error && <p className="text-red-500 text-sm mt-2">{error}</p>}

                    <div className="mt-4 space-y-2">
                        <button type="submit" className="py-2 px-5 inline-block tracking-wide align-middle duration-500 text-base text-center bg-red-500 text-white rounded-md w-full">Reservar</button>
                        <div className="flex space-x-2">
                            <a href="https://wa.me/56900000000" target="_blank" rel="noreferrer" className="w-1/2 py-2 px-3 text-center border border-green-500 text-green-600 rounded-md">WhatsApp</a>
                            <a href="mailto:info@travosy.cl" className="w-1/2 py-2 px-3 text-center border border-slate-300 dark:border-gray-700 rounded-md flex items-center justify-center space-x-1"><FiMail className="w-4 h-4"/><span>Correo</span></a>
                        </div>
                    </div>
                </form>

                <div className="mt-6">
                    <h5 className="text-lg font-medium">Mapa del recorrido</h5>

                    <div className="mt-3">
                        <iframe src={embedUrl} style={{border:'0'}} title="travosy" className="w-full h-[300px] rounded-full"></iframe>
                    </div>
                </div>
            </div>

            <div className="md:hidden fixed bottom-0 start-0 end-0 bg-white dark:bg-slate-900 shadow-[0_-4px_10px_rgba(0,0,0,0.12)] p-3 border-t border-gray-200 dark:border-gray-800">
                <div className="flex items-center justify-between">
                    <div>
                        <p className="text-xs text-slate-500">Total (anticipo 50%)</p>
                        <p className="font-semibold">{formatPrice(total, currency)} / anticipo {formatPrice(deposit, currency)}</p>
                    </div>
                    <div className="flex space-x-2">
                        <a href="https://wa.me/+56966281145" target="_blank" rel="noreferrer" className="py-2 px-3 bg-green-500 text-white rounded-md text-sm">WhatsApp</a>
                        <button onClick={handleSubmit} className="py-2 px-3 bg-red-500 text-white rounded-md text-sm">Reservar</button>
                    </div>
                </div>
            </div>
        </div>
    )
}
