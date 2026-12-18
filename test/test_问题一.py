import sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'code'))
from 问题一 import *
from 共用空间读取 import load_space
from 问题一无障碍 import Lift,service,extend

class LiftChecks(unittest.TestCase):
    def test_times_and_order(self):
        v=service([10,0,4])
        np.testing.assert_array_equal(v[:,0],[3,1,2])
        np.testing.assert_allclose(v[[1,2,0],-1],[40.95,78.35,115.75])
        np.testing.assert_allclose(v[[1,2,0],5],[7.5,40.9,72.3])
    def test_batch_boundary(self):
        v=service([0,7.5,7.6],Lift(capacity=2))
        np.testing.assert_array_equal(v[:,0],[1,1,2])
        self.assertTrue(v[0,6]==v[1,6] and v[2,2]>=v[1,7]+2.7)
        self.assertAlmostEqual(v[1,-1]-v[0,-1],10)
    def test_idle_and_missing(self):
        v=service([20,100,300])
        np.testing.assert_allclose(v[:,-1],[60.95,140.95,340.95])
        with self.assertRaises(ValueError):service([0,30,np.nan])
        with self.assertRaises(ValueError):extend(batch(1,1,{'spill':1}))
    def test_full_audience(self):
        x=np.vstack([run(i,dict(lanes=1)) for i in (93,398,419)])
        d,v=extend(x)
        np.testing.assert_array_equal(d.lastID,1+np.c_[x[:,offset:],v[:,:,-1]].argmax(1))
        for k in range(len(x)):
            a=np.sort(np.r_[x[k,offset:],v[k,:,-1]])
            self.assertEqual(len(a),1329)
            self.assertAlmostEqual(a[1262],d.T95_cond[k])
            self.assertAlmostEqual(a[-1],d.Taud_cond[k])
            self.assertAlmostEqual(d.added[k],max(0,max((v[k,:,-1]-v[k,:,1])-(x[k,0]-v[k,:,1]))))
    def test_longer_service(self):
        x=batch(1,8)
        a,_=extend(x)
        b,v=extend(x,Lift(extra=90))
        self.assertTrue((a.Taud_cond<=b.Taud_cond).all())
        self.assertTrue((v[:,:,5]>=97.5-1e-10).all())

class Verify(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.y,cls.log=run(93,detail=True)
        cls.ev=cls.log[cls.log[:,2]==0]
        cls.q=gate(cls.y)
    def test_single(self):
        np.testing.assert_allclose(trial([15],.3,.5,7)[:,0],[15,22])
    def test_door(self):
        for n in [27,16]:
            rate=.48*1.33
            a,b=trial(np.zeros(n),rate,rate)
            self.assertAlmostEqual(a[-1]-a[0],(n-1)/rate)
            self.assertAlmostEqual(n/rate-a[-1],1/rate)
    def test_series_parallel(self):
        np.testing.assert_allclose(trial(np.zeros(10),2,1)[1],np.arange(10))
        np.testing.assert_allclose(trial(np.zeros(6),-1,4)[0],[0,0,1,1,2,2])
    def test_outside(self):
        np.testing.assert_allclose(trial(np.zeros(3),1,2,10,1)[0],[0,10,20])
        np.testing.assert_allclose(trial(np.zeros(3),1,2,10,4)[0],[0,1,2])
        np.testing.assert_array_equal(run(93,dict(post=1.25))[offset:],self.y[offset:])
    def test_geometry(self):
        z,c=load_space()
        self.assertTrue(z['J1']!=c['J1'] and z['J2']!=c['J2'])
        self.assertEqual(len(seat),1326)
        self.assertTrue(np.isnan(read(8).iloc[2,3:7].astype(float)).all())
        for a in AR.values():
            self.assertTrue((a[:,2]>a[:,1]).all())
            self.assertAlmostEqual(sum(a[:,2]-a[:,1]),76)
        self.assertAlmostEqual(sum(1/self.q[36:39,8]),4.3758)
    def test_flows(self):
        for y in [self.y,run(9,{'fixed':1}),run(11,{'closed':1,'three':1})]:
            q=gate(y)[:,0]
            self.assertEqual((sum(q[:6]),sum(q[6:15]),sum(q[15:17]),sum(q[21:23])),(527,1010,316,316))
            self.assertEqual(sum(q[36:39]),sum(q[39:44]))
            self.assertEqual(sum(q[39:48]),1326)
            self.assertTrue(y[0]>=y[18])
        self.assertEqual(sum(gate(run(9,{'pp':0}))[36:39,0]),1326)
        self.assertTrue(np.all(q[[6,14,39,43]]==0))
    def test_mass_and_capacity(self):
        n=np.zeros(96);gone=set();unlocated=set(range(1,1330));tracking=set()
        for i,t,_,g,a,b,_,_,m in self.ev:
            if a>=0:n[int(a)]-=m
            else:unlocated.remove(i);tracking.add(i)
            if b>=0:n[int(b)]+=m
            if 39<=g<=47:
                self.assertNotIn(i,gone);gone.add(i);tracking.remove(i)
            self.assertEqual(len(unlocated)+len(gone)+len(tracking),1329)
            if t<60:self.assertIn(1329,unlocated)
            self.assertTrue(np.all(n[:G]>=0) and np.all(n[:G]<=self.q[:,10]))
        self.assertEqual(tracking,{1327,1328,1329})
        self.assertEqual(gone,set(range(1,1327)))
        self.assertEqual(len(unlocated),0)
        self.assertAlmostEqual(self.ev[self.ev[:,0]==1329][0,7],60)
    def test_two_lanes(self):
        for s in range(2):
            a=17+s
            for j in (a,a+38):
                self.assertGreater(self.q[j,0],0)
                self.assertEqual(self.q[j,0],self.q[j+2,0])
                self.assertAlmostEqual(1/self.q[j,8],[.96354,.98172][s])
                np.testing.assert_array_equal(self.q[[j,j+2,j+4],10],[13,5,13])
            self.assertEqual(self.q[a,0]+self.q[a+38,0],self.q[15+s,0])
            self.assertEqual(self.q[15+s,0],self.q[21+s,0])
        legs={}
        for i,t,_,j,src,dest,enter,arr,m in self.ev:
            if 15<=j<=22 or 55<=j<=58:legs.setdefault(i,[]).append((int(j),arr-enter))
        self.assertEqual(len(legs),316)
        for rows in legs.values():
            (d,_),(a,x),(b,y),(j,z)=rows
            self.assertIn(a,[d+2,d+40])
            self.assertEqual((b,j),(a+2,d+6))
            self.assertAlmostEqual(x,3.36*np.hypot(1,7/11)/(.95*.9))
            self.assertAlmostEqual(y,1.4/(1.19*.9))
            self.assertAlmostEqual(z,x)
    def test_stair_modes(self):
        with self.assertRaises(ValueError):run(1,dict(lanes=3))
        self.assertEqual(gate(run(1,dict(lanes=1)))[55:,0].sum(),0)
        for cfg in [dict(rho=2),dict(bq=.75),dict(rail=.2),dict(boost=17)]:
            q=gate(run(1,cfg))
            self.assertEqual(q[17,8],q[55,8])
            self.assertEqual(sum(q[[17,18,55,56],0]),316)
    def test_conditional_last(self):
        x=np.array([run(i) for i in [324,376]])
        x[:,11:14]=[[1,500,2],[500,1,2]]
        d,_=extend(x)
        np.testing.assert_array_equal(d.lastID,[1328,1327])
    def test_pool_coordinate(self):
        np.testing.assert_allclose(S[:527,5],seat.l1.iloc[:527])
        self.assertEqual(len(np.unique(S[:527,5])),19)
        self.assertTrue((S[:527,6]==0).all())
        # Independent first leg: elapsed between row release and A arrival.
        _,log=run(1,detail=True)
        a=log[(log[:,2]==0)&(log[:,3]<6)]
        self.assertEqual(len(a),527)
        i=a[:,0].astype(int)-1
        j=a[:,3].astype(int)
        k=np.minimum(j,5-j)
        dist=abs(seat.l1.to_numpy()[i]-np.array([1.55,13.55,20.55])[k])*np.hypot(1,1/12)+4.4*(k!=2)
        np.testing.assert_allclose(a[:,7]-a[:,6],dist/(1.19*base['bv'])+5,atol=1e-8)
    def test_per_gate_clock(self):
        for j in range(G):
            r=self.ev[self.ev[:,3]==j]
            self.assertTrue(np.all(np.diff(r[:,1])+1e-7>=r[:-1,8]*self.q[j,8]))
            self.assertAlmostEqual((r[:,1]-r[:,7]).sum(),self.q[j,3])
        self.assertTrue(all(self.q[36:44,0]>0))
    def test_missing(self):
        self.assertTrue(np.isnan(bounds(180,[30,None,45])[1]))
        self.assertTrue(np.isnan(bounds(180,[30,40,45],hi=[100,100,None])[1]))
        self.assertEqual(bounds(180,[30,190,100]),(190,np.nan))
        self.assertEqual(bounds(180,[30,40,50],[0,0,0],[100,100,100]),(180,180))
        b=np.array([30,40,50]);r=np.array([200,50,20])
        self.assertEqual(bounds(180,b,r,r),(230,230))
        self.assertEqual(180+max(0,max(r-(180-b))),230)
        self.assertEqual(run(1,dict(spill=1))[15],3)
    def test_replay(self):
        y,z=run(93,detail=True)
        np.testing.assert_array_equal(y,self.y);np.testing.assert_array_equal(z,self.log)
        self.assertAlmostEqual(y[0],sum(y[3:7]))
        self.assertEqual(y[0],y[offset:].max())
    def test_choice(self):
        a=self.log[self.log[:,2]==1]
        df=pd.DataFrame(a,columns='id t op stage node choice cost prob draw'.split())
        prob=df.groupby(['id','stage']).prob.sum()
        np.testing.assert_allclose(prob,1)
        self.assertTrue((df.loc[df.stage==0,'cost']>12).all())
        self.assertTrue((df.loc[df.stage==1,'cost']>6).all())
        # Unseen downstream F clocks must not alter the first decision before anyone reaches F.
        _,b=run(93,{'boost':-2},True)
        t=self.ev[self.ev[:,3]==36][:,1].min()
        np.testing.assert_array_equal(a[a[:,1]<t],b[(b[:,2]==1)&(b[:,1]<t)])
    def test_pair_and_progress(self):
        summary=self.log[self.log[:,2]==2][:N]
        ix=summary[:,0]!=summary[:,3]
        self.assertTrue(ix.sum()>0)
        for i in np.where(ix)[0]:
            self.assertEqual(summary[i,3],summary[i-1,3])
            self.assertTrue(summary[i,6]>=summary[i-1,6]+base['hr']-1e-7)
            self.assertLessEqual(abs(summary[i,4]-summary[i-1,4]),5)
        t=table(batch(1,8))
        self.assertTrue((np.diff(t[['first','T50','T90','T95','Twalk']],axis=1)>=0).all())
        self.assertTrue(t.Taud.isna().all() and t.upper.isna().all())
        np.testing.assert_allclose(t['first']+(t.T95-t['first'])+t['tail'],t.Twalk)
if __name__=='__main__':unittest.main()
