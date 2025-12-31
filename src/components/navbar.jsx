import React, { useState, useEffect, useRef  } from 'react';
import { Link } from "react-router-dom";

import logoDark from "../assets/images/logo-dark.svg"
import logoLight from "../assets/images/logo-light.svg"
import logoWhite from "../assets/images/logo-white.svg"
import userImg from '../assets/images/client/16.jpg'

import {FiSearch, FiUser, FiHelpCircle, FiSettings, FiLogOut} from '../assets/icons/vander'
import { fetchDestinations } from "../services/api";

const adventureSections = [
    {
        title: "Aventura",
        items: [
            { label: "Hiking & Trekking", to: "/grid/trekking" },
            { label: "Rafting & Kayak", to: "/grid/rafting" },
            { label: "Bicycle", to: "/grid/bicicleta" },
            { label: "Overland / 4x4", to: "/grid/overland" },
            { label: "Explorador", to: "/grid/explorer" },
        ],
    },
    {
        title: "Cultura & Urbano",
        items: [
            { label: "In-depth Cultural", to: "/grid/cultural" },
            { label: "Food & Culinary", to: "/grid/culinario" },
            { label: "Festival & Events", to: "/grid/festivales" },
            { label: "Health, Spa & Wellness", to: "/grid/wellness" },
        ],
    },
    {
        title: "Naturaleza",
        items: [
            { label: "River Cruise", to: "/grid/cruceros-fluviales" },
            { label: "Safari", to: "/grid/safari" },
            { label: "Sailing", to: "/grid/navegacion" },
            { label: "Montaña & Nevados", to: "/grid/montana" },
        ],
    },
];

const slugify = (str = '') =>
    str
        .normalize('NFD')
        .replace(/[\u0300-\u036f]/g,'')
        .toLowerCase()
        .replace(/[^a-z0-9]+/g,'-')
        .replace(/(^-|-$)/g,'');

export default function Navbar({navclass, navlight, manuclass}){
    let [scrolling, setScrolling] = useState(false);
    let [isToggle, setToggle] = useState(false);
    let [manu , setManu] = useState('');
    let [subManu , setSubManu] = useState('');
    let [isOpen, setIsOpen] = useState(false);
    let [userManu, setUserManu] = useState(false);
    const [destSections, setDestSections] = useState([]);

    let dropdownRef = useRef(null);
    let userRef = useRef(null)

    useEffect(()=>{
        const handleScroll = () => {
            const isScrolling = window.scrollY > 50;
            setScrolling(isScrolling);
        };

        const handleOutsideClick = (event) => {
            if (dropdownRef.current && !dropdownRef.current.contains(event.target)) {
              setIsOpen(false);
            }
          };

        const userOutsideClick = (e) =>{
            if(userRef.current && !userRef.current.contains(e.target)){
                setUserManu(false)
            }
        }

        window.addEventListener('scroll', handleScroll);
        window.addEventListener('click', handleOutsideClick);
        window.addEventListener('click', userOutsideClick);
        
        let current = window.location.pathname
        setManu(current)
        setSubManu(current)
        window.scrollTo(0, 0);

        fetchDestinations()
            .then((data)=>{
                const grouped = data.reduce((acc, dest)=>{
                    const title = dest.region || dest.country || dest.name;
                    if(!acc[title]) acc[title] = new Set();
                    if(dest.city) acc[title].add(dest.city);
                    return acc;
                }, {});
                const sections = Object.entries(grouped).map(([title, citiesSet])=>({
                    title,
                    items: Array.from(citiesSet).map((city)=>({
                        label: city,
                        to: `/grid/${slugify(city)}`,
                    })),
                })).sort((a,b)=>a.title.localeCompare(b.title));
                setDestSections(sections);
            })
            .catch((err)=>console.error("Destinations fetch error", err));

        return () => {
            window.removeEventListener('scroll', handleScroll);
            window.removeEventListener('click', handleOutsideClick);
            window.removeEventListener('click', userOutsideClick);
          };
    },[])

    const toggleMenu = () =>{
        setToggle(!isToggle)
      }

    const isItemActive = (item) => (item.activePaths || []).includes(manu);

    const hasOpenChild = (children = []) => {
        return children.some((child) => child.id === subManu || (child.children && hasOpenChild(child.children)));
    }

    const isSubMenuOpen = (item) => {
        if(item.megaSections && item.megaSections.length){
            return subManu === item.id;
        }
        if(!item.children || !item.children.length) return false;
        return (item.activePaths || []).includes(subManu) || subManu === item.id || hasOpenChild(item.children);
    }

    const handleSubMenuToggle = (e, id) => {
        e.preventDefault();
        setSubManu(subManu === id ? '' : id);
    }

    const menuItems = [
        {
            id: 'destinations',
            label: 'Destinos',
            activePaths: ['/destinations', '/grid'],
            megaSections: destSections,
            megaTitle: 'Destinos por región',
        },
        {
            id: 'adventure',
            label: 'Adventure Styles',
            activePaths: ['/grid'],
            megaSections: adventureSections,
            megaTitle: 'Adventure Styles',
        },
        {
            id: 'listing',
            label: 'Listing',
            parentClass: 'parent-parent-menu-item',
            activePaths: ['/grid','/grid-left-sidebar','/grid-right-sidebar','/list','/list-left-sidebar','/list-right-sidebar','/tour-detail-one','/tour-detail-two','/listing-item','/grid-item','/list-item','/detail-item'],
            children: [
                {
                    id: 'listing-grid',
                    label: 'Tour Grid',
                    activePaths: ['/grid','/grid-left-sidebar','/grid-right-sidebar','/grid-item'],
                    children: [
                        { label: 'Grid', to: '/grid', activePaths: ['/grid'] },
                        { label: 'Grid Left Sidebar', to: '/grid-left-sidebar', activePaths: ['/grid-left-sidebar'] },
                        { label: 'Grid Right Sidebar', to: '/grid-right-sidebar', activePaths: ['/grid-right-sidebar'] },
                    ],
                },
                {
                    id: 'listing-list',
                    label: 'Tour List',
                    activePaths: ['/list-item','/list','/list-left-sidebar','/list-right-sidebar'],
                    children: [
                        { label: 'List', to: '/list', activePaths: ['/list'] },
                        { label: 'List Left Sidebar', to: '/list-left-sidebar', activePaths: ['/list-left-sidebar'] },
                        { label: 'List Right Sidebar', to: '/list-right-sidebar', activePaths: ['/list-right-sidebar'] },
                    ],
                },
                {
                    id: 'listing-detail',
                    label: ' Tour Detail ',
                    activePaths: ['/detail-item','/tour-detail-one','/tour-detail-two'],
                    children: [
                        { label: 'Tour Detail One', to: '/tour-detail-one', activePaths: ['/tour-detail-one'] },
                        { label: 'Tour Detail Two', to: '/tour-detail-two', activePaths: ['/tour-detail-two'] },
                    ],
                },
            ],
        },
        {
            id: 'pages',
            label: 'Pages',
            parentClass: 'parent-parent-menu-item',
            activePaths: ['/page-item','/aboutus','/user-item','/user-profile','/user-billing','/user-payment','/user-invoice','/user-social','/user-notification','/user-setting','/help-item','/helpcenter','/helpcenter-faqs','/helpcenter-guides','/helpcenter-support','/auth-item','/login','/signup','/forgot-password','/lock-screen','/utility-item','/terms','/privacy','/special-item','/comingsoon','/maintenance','/404'],
            children: [
                { label: 'About Us', to: '/aboutus', activePaths: ['/aboutus'] },
                {
                    id: 'account',
                    label: ' My Account',
                    activePaths: ['/user-item', '/user-profile','/user-billing','/user-payment','/user-invoice','/user-social','/user-notification','/user-setting'],
                    children: [
                        { label: 'User Account', to: '/user-profile', activePaths: ['/user-profile'] },
                        { label: 'Payment', to: '/user-payment', activePaths: ['/user-payment'] },
                        { label: 'Invoice', to: '/user-invoice', activePaths: ['/user-invoice'] },
                        { label: 'Social', to: '/user-social', activePaths: ['/user-social'] },
                        { label: 'Notification', to: '/user-notification', activePaths: ['/user-notification'] },
                        { label: 'Setting', to: '/user-setting', activePaths: ['/user-setting'] },
                    ],
                },
                {
                    id: 'helpcenter',
                    label: 'Helpcenter ',
                    activePaths: ['/help-item','/helpcenter','/helpcenter-faqs','/helpcenter-guides','/helpcenter-support'],
                    children: [
                        { label: 'Overview', to: '/helpcenter', activePaths: ['/helpcenter'] },
                        { label: 'FAQs', to: '/helpcenter-faqs', activePaths: ['/helpcenter-faqs'] },
                        { label: 'Guides', to: '/helpcenter-guides', activePaths: ['/helpcenter-guides'] },
                        { label: 'Support', to: '/helpcenter-support', activePaths: ['/helpcenter-support'] },
                    ],
                },
                {
                    id: 'auth',
                    label: ' Auth Pages ',
                    activePaths: ['/auth-item', '/login','/signup','/forgot-password','/lock-screen'],
                    children: [
                        { label: ' Login', to: '/login', activePaths: ['/login'] },
                        { label: ' Signup', to: '/signup', activePaths: ['/signup'] },
                        { label: ' Forgot Password', to: '/forgot-password', activePaths: ['/forgot-password'] },
                        { label: ' Lock Screen', to: '/lock-screen', activePaths: ['/lock-screen'] },
                    ],
                },
                {
                    id: 'utility',
                    label: ' Utility ',
                    activePaths: ['/utility-item', '/terms','/privacy'],
                    children: [
                        { label: 'Terms of Services', to: '/terms', activePaths: ['/terms'] },
                        { label: 'Privacy Policy', to: '/privacy', activePaths: ['/privacy'] },
                    ],
                },
                {
                    id: 'special',
                    label: ' Special ',
                    activePaths: ['/special-item', '/comingsoon','/maintenance','/404'],
                    children: [
                        { label: ' Coming Soon', to: '/comingsoon', activePaths: ['/comingsoon'] },
                        { label: ' Maintenance', to: '/maintenance', activePaths: ['/maintenance'] },
                        { label: ' 404!', to: '/404', activePaths: ['/404'] },
                    ],
                },
            ],
        },
        {
            id: 'blog',
            label: 'Blog',
            activePaths: ['/blogs', '/blog-standard','/blog-detail', '/blog-item'],
            children: [
                { label: ' Blogs', to: '/blogs', activePaths: ['/blogs'] },
                { label: ' Blog Standard', to: '/blog-standard', activePaths: ['/blog-standard'] },
                { label: ' Blog Detail', to: '/blog-detail', activePaths: ['/blog-detail'] },
            ],
        },
        { id: 'contact', label: 'Contact Us', to: '/contact', activePaths: ['/contact'] },
    ];

    const renderMenuItems = (items, level = 0) => {
        return items.map((item)=> {
            const hasChildren = item.children && item.children.length > 0;
            const hasMega = item.megaSections && item.megaSections.length > 0;
            const open = isSubMenuOpen(item);
            const active = isItemActive(item);
            const liClasses = ['relative'];

            if(hasChildren || hasMega){
                liClasses.push('has-submenu');
                liClasses.push(item.parentClass ? item.parentClass : 'parent-menu-item');
            }

            if(active){
                liClasses.push('active');
            }

            const arrowClass = level === 0 ? 'menu-arrow' : 'submenu-arrow';

            return(
                <li
                    key={item.id || item.to}
                    className={liClasses.join(' ')}
                    onMouseEnter={()=> hasMega && setSubManu(item.id)}
                >
                    {hasMega ? (
                        <>
                            <Link to="#" onClick={(e)=>handleSubMenuToggle(e, item.id)}>{item.label}</Link><span className={arrowClass}></span>
                            {open && (
                                <div
                                    className="absolute left-1/2 -translate-x-1/2 top-full lg:mt-4 mt-2 w-[92vw] max-w-4xl bg-white dark:bg-slate-900 rounded-md shadow-lg dark:shadow-gray-800 p-6 border border-gray-100 dark:border-gray-800 z-50"
                                    onMouseEnter={()=>setSubManu(item.id)}
                                    onMouseLeave={()=>setSubManu('')}
                                >
                                    <h5 className="text-lg font-semibold mb-4">{item.megaTitle || item.label}</h5>
                                    <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-3 gap-6">
                                        {item.megaSections.map((section)=>(
                                            <div key={section.title}>
                                                <p className="font-semibold mb-2">{section.title}</p>
                                                <ul className="space-y-1 text-sm">
                                                    {section.items.map((place)=>(
                                                        <li key={`${section.title}-${place.label}`}>
                                                            <Link to={place.to} className="hover:text-red-500" onClick={()=>setSubManu('')}>{place.label}</Link>
                                                        </li>
                                                    ))}
                                                    {section.seeAll && (
                                                        <li className="mt-2">
                                                            <Link to={section.seeAll} className="text-red-500 font-semibold hover:underline" onClick={()=>setSubManu('')}>Ver todos</Link>
                                                        </li>
                                                    )}
                                                </ul>
                                            </div>
                                        ))}
                                    </div>
                                </div>
                            )}
                        </>
                    ) : hasChildren ? (
                        <>
                            <Link to="#" onClick={(e)=>handleSubMenuToggle(e, item.id)}>{item.label}</Link><span className={arrowClass}></span>
                            <ul className={`submenu ${open ? 'open' : ''}`}>
                                {renderMenuItems(item.children, level + 1)}
                            </ul>
                        </>
                    ) : (
                        <Link to={item.to} className="sub-menu-item">{item.label}</Link>
                    )}
                </li>
            )
        })
    }

    return(
        <nav id="topnav" className={`${navclass} ${scrolling ? 'nav-sticky' : ''}`}>
            <div className="container relative">
                {navlight && (
                    <Link className="logo" to="/">
                        <span className="inline-block dark:hidden">
                            <img src={logoDark} className="h-7 l-dark" alt=""/>
                            <img src={logoLight} className="h-7 l-light" alt=""/>
                        </span>
                        <img src={logoWhite} className="hidden dark:inline-block" alt=""/>
                    </Link>
                )}
                {!navlight && (
                    <Link className="logo" to="/">
                        <div>
                            <img src={logoDark} className="h-7 inline-block dark:hidden" alt=""/>
                            <img src={logoWhite} className="h-7 hidden dark:inline-block" alt=""/>
                        </div>
                    </Link>
                )}

                <div className="menu-extras">
                    <div className="menu-item">
                        <Link to="#" className={`navbar-toggle ${isToggle ? 'open' : ''}`} id="isToggle" onClick={() =>toggleMenu()}>
                            <div className="lines">
                                <span></span>
                                <span></span>
                                <span></span>
                            </div>
                        </Link>
                    </div>
                </div>

                <ul className="buy-button list-none mb-0 space-x-1">
                    {navlight === true ? (
                        <li className="dropdown inline-block relative pe-1" ref={dropdownRef}>
                            <button className="dropdown-toggle align-middle inline-flex search-dropdown" type="button" onClick={()=>setIsOpen(!isOpen)}>
                                <FiSearch className="size-5 dark-icon"></FiSearch>
                                <FiSearch className="size-5 white-icon text-white"></FiSearch>
                            </button>
                            {isOpen && (
                                <div className="dropdown-menu absolute overflow-hidden end-0 m-0 mt-5 z-10 md:w-52 w-48 rounded-md bg-white dark:bg-slate-900 shadow dark:shadow-gray-800">
                                    <div className="relative">
                                        <FiSearch className="size-4 absolute top-[9px] end-3"></FiSearch>
                                        <input type="text" className="h-9 px-3 pe-10 w-full border-0 focus:ring-0 outline-none bg-white dark:bg-slate-900" name="s" id="searchItem" placeholder="Search..."/>
                                    </div>
                                </div>
                            )}
                        </li>
                    ) : (

                        <li className="dropdown inline-block relative pe-1" ref={dropdownRef}>
                            <button className="dropdown-toggle align-middle inline-flex search-dropdown" type="button" onClick={()=>setIsOpen(!isOpen)}>
                                <FiSearch className="size-5"></FiSearch>
                            </button>
                            {isOpen && (
                                <div className="dropdown-menu absolute overflow-hidden end-0 m-0 mt-5 z-10 md:w-52 w-48 rounded-md bg-white dark:bg-slate-900 shadow dark:shadow-gray-800">
                                    <div className="relative">
                                        <FiSearch className="size-4 absolute top-[9px] end-3"></FiSearch>
                                        <input type="text" className="h-9 px-3 pe-10 w-full border-0 focus:ring-0 outline-none bg-white dark:bg-slate-900" name="s" id="searchItem" placeholder="Search..."/>
                                    </div>
                                </div>
                            )}
                        </li>
                    )}

            
                    <li className="dropdown inline-block relative ps-0.5" ref={userRef}>
                        <button className="dropdown-toggle items-center" type="button" onClick={()=>setUserManu(!userManu)}>
                            <span className="size-8 inline-flex items-center justify-center tracking-wide align-middle duration-500 text-base text-center rounded-md border border-red-500 bg-red-500 text-white"><img src={userImg} className="rounded-md" alt=""/></span>
                        </button>
                        {userManu && (
                            <div className="dropdown-menu absolute end-0 m-0 mt-4 z-10 w-48 rounded-md overflow-hidden bg-white dark:bg-slate-900 shadow dark:shadow-gray-800 ">
                                <ul className="py-2 text-start">
                                    <li>
                                        <Link to="/user-profile" className="flex items-center font-medium py-2 px-4 dark:text-white/70 hover:text-red-500 dark:hover:text-white"><FiUser className="size-4 me-2"></FiUser>Profile</Link>
                                    </li>
                                    <li>
                                        <Link to="/helpcenter" className="flex items-center font-medium py-2 px-4 dark:text-white/70 hover:text-red-500 dark:hover:text-white"><FiHelpCircle className="size-4 me-2"></FiHelpCircle>Helpcenter</Link>
                                    </li>
                                    <li>
                                        <Link to="/user-setting" className="flex items-center font-medium py-2 px-4 dark:text-white/70 hover:text-red-500 dark:hover:text-white"><FiSettings className="size-4 me-2"></FiSettings>Settings</Link>
                                    </li>
                                    <li className="border-t border-gray-100 dark:border-gray-800 my-2"></li>
                                    <li>
                                        <Link to="/login" className="flex items-center font-medium py-2 px-4 dark:text-white/70 hover:text-red-500 dark:hover:text-white"><FiLogOut className="size-4 me-2"></FiLogOut>Logout</Link>
                                    </li>
                                </ul>
                            </div>
                        )}
                    </li>
                </ul>

                <div id="navigation" style={{display: isToggle === true ? 'block' : 'none'}}>
                    <ul className={`navigation-menu ${manuclass}`}>
                        {renderMenuItems(menuItems)}
                    </ul>
                </div>
            </div>
        </nav>
    )
}
