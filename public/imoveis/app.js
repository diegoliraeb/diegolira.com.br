const nav=document.querySelector('#nav'),menu=document.querySelector('.menu-toggle');
function closeMenu(){menu.setAttribute('aria-expanded','false');menu.setAttribute('aria-label','Abrir menu');nav.classList.remove('open')}
menu.addEventListener('click',()=>{const open=menu.getAttribute('aria-expanded')!=='true';menu.setAttribute('aria-expanded',String(open));menu.setAttribute('aria-label',open?'Fechar menu':'Abrir menu');nav.classList.toggle('open',open)});
nav.querySelectorAll('a').forEach(a=>a.addEventListener('click',closeMenu));
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&menu.getAttribute('aria-expanded')==='true'){closeMenu();menu.focus()}});
const interest=document.querySelector('#interest'),message='Olá, Diego! Conheci o Buriti Garden Prime pelo seu site e gostaria de receber a apresentação, os valores e as opções de terrenos disponíveis.';
function updateContact(){document.querySelector('#lead-whatsapp').href='https://wa.me/5582982223895?text='+encodeURIComponent(message+(interest.value?'\nMeu interesse: '+interest.value+'.':''))}
interest.addEventListener('change',updateContact);updateContact();
const filters=document.querySelectorAll('[data-filter]'),items=document.querySelectorAll('.gallery-item');
filters.forEach(button=>button.addEventListener('click',()=>{filters.forEach(b=>b.setAttribute('aria-pressed',String(b===button)));let count=0;items.forEach(item=>{item.hidden=button.dataset.filter!=='all'&&item.dataset.category!==button.dataset.filter;if(!item.hidden)count++});document.querySelector('#gallery-status').textContent=count+' imagens. Perspectivas artísticas e fotografias do local identificadas ao ampliar.'}));
const lightbox=document.querySelector('#lightbox'),lightboxImage=lightbox.querySelector('img'),lightboxTitle=document.querySelector('#lightbox-title'),lightboxCount=document.querySelector('#lightbox-count');
let previousOverflow='',currentImage=0;
const visibleImages=()=>Array.from(items).filter(item=>!item.hidden);
function showImage(index){
 const images=visibleImages();if(!images.length)return;
 currentImage=(index+images.length)%images.length;
 const item=images[currentImage],source=item.querySelector('img');
 lightboxImage.src=source.src;lightboxImage.alt=source.alt;
 lightboxTitle.textContent=item.dataset.caption;
 lightboxCount.textContent=(currentImage+1)+' de '+images.length;
 const next=new Image();next.src=images[(currentImage+1)%images.length].querySelector('img').src;
}
items.forEach(item=>item.addEventListener('click',()=>{
 showImage(visibleImages().indexOf(item));previousOverflow=document.body.style.overflow;
 document.body.style.overflow='hidden';lightbox.showModal();
}));
lightbox.querySelector('.lightbox-prev').addEventListener('click',()=>showImage(currentImage-1));
lightbox.querySelector('.lightbox-next').addEventListener('click',()=>showImage(currentImage+1));
lightbox.querySelector('.close-dialog').addEventListener('click',()=>lightbox.close());
lightbox.addEventListener('keydown',e=>{
 if(e.key==='ArrowRight'){e.preventDefault();showImage(currentImage+1)}
 if(e.key==='ArrowLeft'){e.preventDefault();showImage(currentImage-1)}
});
lightbox.addEventListener('click',e=>{if(e.target===lightbox)lightbox.close()});
lightbox.addEventListener('close',()=>{document.body.style.overflow=previousOverflow});
document.querySelector('#year').textContent=new Date().getFullYear();
if(!matchMedia('(prefers-reduced-motion: reduce)').matches&&'IntersectionObserver'in window){const observer=new IntersectionObserver(entries=>entries.forEach(entry=>{if(entry.isIntersecting){entry.target.classList.add('visible');observer.unobserve(entry.target)}}),{threshold:.08});document.querySelectorAll('.reveal').forEach(el=>{el.classList.add('animate');observer.observe(el)})}
