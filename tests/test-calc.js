const C = require('../js/calc-core.js');
const assert = require('assert');
const kosong = require('../data/harga.json');
// 1. Harga kosong → tidak ada angka, pesan hubungi
let r = C.hitungNota({rangkap:'2',finishing:'biasa',ukuran:'full-f4',rim:3,plat:false,warna:false}, kosong);
assert.strictEqual(r.ok,false); assert.strictEqual(r.total,null); assert.ok(r.pesan.includes('Hubungi'));
// 2. Harga contoh uji (BUKAN harga resmi) → hitung diskon & total
const uji = JSON.parse(JSON.stringify(kosong));
uji.nota_ncr.matriks['2'].biasa = 1000; uji.nota_ncr.plat_baru = 500; uji.nota_ncr.tambahan_warna_per_rangkap['2'] = 200;
uji.nota_ncr.diskon_bertingkat = [{min_rim:5,persen:5},{min_rim:15,persen:10}];
r = C.hitungNota({rangkap:'2',finishing:'biasa',ukuran:'full-f4',rim:5,plat:true,warna:true}, uji);
assert.strictEqual(r.ok,true); assert.strictEqual(r.subtotal,5000); assert.strictEqual(r.diskonPct,5);
assert.strictEqual(r.total, 5000-250+500+200); assert.strictEqual(r.buku, 50);
r = C.hitungNota({rangkap:'2',finishing:'biasa',ukuran:'full-f4',rim:15,plat:false,warna:false}, uji);
assert.strictEqual(r.diskonPct,10); assert.strictEqual(r.total, 15000-1500);
// 3. Rim minimal 1 dan input salah tidak meledak
r = C.hitungNota({rangkap:'9',finishing:'x',ukuran:'zzz',rim:0}, uji); assert.strictEqual(r.ok,false);
// 4. Custom: dimensi relevan, luas m2
let c = C.hitungCustom({jenis:'banner',panjang:'100',lebar:'200',jumlah:2}, kosong);
assert.strictEqual(c.ok,false); assert.strictEqual(c.areaM2, 4); // 100*200/10000*2
c = C.hitungCustom({jenis:'banner',panjang:'100',lebar:'200',jumlah:2}, {produk_custom:{satuan_harga_per_m2:50000,biaya_finishing:null}});
assert.strictEqual(c.total, 200000);
c = C.hitungCustom({jenis:'kartu-nama',jumlah:100}, {produk_custom:{satuan_harga_per_pcs:300}});
assert.strictEqual(c.total, 30000); assert.strictEqual(c.areaM2, null);
// 5. Validasi penawaran
const e = C.validasiPenawaran({nama:'',wa:'123',produk:'',jumlah:''});
assert.ok(e.nama && e.wa && e.produk && e.jumlah);
assert.deepStrictEqual(C.validasiPenawaran({nama:'Budi',wa:'0812-3137-922',produk:'Banner',jumlah:'10'}), {});
// 6. WA link: nomer dan encoding
const link = C.waLink('6281231379922','Halo & test');
assert.ok(link.startsWith('https://wa.me/6281231379922?text=Halo%20%26%20test'));
// 7. Tidak ada nomor WhatsApp Rejeki Cetak di kode
const fs=require('fs'); const all=fs.readFileSync(__dirname+'/../js/calc-core.js','utf8')+fs.readFileSync(__dirname+'/../data/site.json','utf8');
assert.ok(!all.includes('6285235300088'), 'nomor Rejeki ditemukan');
console.log('ALL CALC TESTS PASSED');
